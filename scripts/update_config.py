#!/usr/bin/env python
"""Bilge repo adlarını config/models.yaml'a yazar (yorumları koruyarak, satır bazlı düzenleme).

Repo'yu HF'te inceler ve otomatik karar verir:
  • Zaten MLX formatındaysa (config.json'da `quantization` var) → path = repo, convert = false
  • Sadece GGUF varsa → backend = ollama, path = hf.co/<repo>:<Q4_K_M|Q8_0>
  • Aksi halde → convert = true, path = models/<repo-adı>-<quant>
  • Translate modeli: chat şablonunda `source_lang_code` varsa prompt_style = translategemma, yoksa chat
  • Embedding: config_sentence_transformers.json'daki prompt adlarından query/doc ayarı

  uv run scripts/update_config.py --1b "$BILGE_1B_REPO" --embed "$BILGE_EMBED_REPO"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from huggingface_hub import HfApi, hf_hub_download  # noqa: E402

SLOTS = {"1b": "Bilge-1B-base", "9b": "Bilge-9B-base", "it": "Bilge-gemma3-27B-it",
         "translate": "Bilge-gemma3-27B-translate", "embed": "Bilge-embedding-1B"}


def inspect_repo(repo: str, entry: dict) -> dict:
    api = HfApi()
    info = api.model_info(repo)  # repo yoksa burada hata verir
    files = [s.rfilename for s in info.siblings]
    upd = {"source_repo": repo}
    if info.gated:
        print(f"  ⚠ {repo} GATED ({info.gated}). HF'te lisansı kabul edip `uv run hf auth login` yapmalısın.")
    if entry["kind"] == "embedding":
        upd.update(path=repo, query_kwargs={}, doc_kwargs={})
        if "config_sentence_transformers.json" in files:
            p = json.loads(Path(hf_hub_download(repo, "config_sentence_transformers.json")).read_text()).get("prompts", {}) or {}
            q = next((k for k in p if "query" in k.lower()), None)
            d = next((k for k in p if any(s in k.lower() for s in ("document", "passage", "corpus"))), None)
            upd["query_kwargs"] = {"prompt_name": q} if q else {}
            upd["doc_kwargs"] = {"prompt_name": d} if d else {}
            if "jina" in json.dumps(p).lower() or any(f.endswith("custom_st.py") for f in files):
                if q:
                    upd["query_kwargs"]["task"] = q
                if d:
                    upd["doc_kwargs"]["task"] = d
            print(f"  embedding prompt'ları: query={q!r} doc={d!r}")
        else:
            print("  config_sentence_transformers.json bulunamadı.")
        return upd

    has_st = any(f.endswith(".safetensors") for f in files)
    ggufs = [f for f in files if f.endswith(".gguf")]
    cfg = {}
    if "config.json" in files:
        cfg = json.loads(Path(hf_hub_download(repo, "config.json")).read_text())
    if has_st and ("quantization" in cfg or "quantization_config" in cfg and "mlx" in repo.lower()):
        upd.update(path=repo, convert=False, backend="mlx")
        q = (cfg.get("quantization") or {}).get("bits")
        if q:
            upd["quant"] = f"{q}bit"
        print(f"  MLX formatında bulundu → doğrudan kullanılacak ({upd.get('quant')})")
    elif has_st:
        name = repo.split("/")[-1]
        upd.update(path=f"models/{name}-{entry.get('quant','8bit')}", convert=True, backend="mlx")
        print(f"  safetensors → MLX'e dönüştürülecek ({entry.get('quant')}) → {upd['path']}")
    elif ggufs:
        pref = "Q4_K_M" if entry.get("quant") == "4bit" else "Q8_0"
        tags = []
        for file in ggufs:
            match = re.search(r"(?:^|[._-])(I?Q\d(?:_[A-Z0-9]+)*|BF16|F16|F32)(?:-\d{5}-of-\d{5})?\.gguf$", file, re.I)
            if match:
                tags.append(match[1].upper())
        if not tags:
            raise SystemExit(f"  ✖ {repo}: GGUF dosyalarının kuantizasyon etiketi belirlenemedi: {ggufs[:5]}")
        tag = pref if pref in tags else tags[0]
        upd.update(path=f"hf.co/{repo}:{tag}", convert=False, backend="ollama")
        print(f"  Sadece GGUF var → Ollama backend: {upd['path']}  (ollama serve açık olmalı)")
    else:
        raise SystemExit(f"  ✖ {repo}: safetensors veya gguf bulunamadı. Dosyalar: {files[:20]}")

    if entry["kind"] == "translate":
        tmpl = ""
        for f in ("chat_template.jinja", "tokenizer_config.json", "chat_template.json"):
            if f in files:
                tmpl += Path(hf_hub_download(repo, f)).read_text()
        upd["prompt_style"] = "translategemma" if "source_lang_code" in tmpl else "chat"
        print(f"  çeviri prompt stili: {upd['prompt_style']}")
    return upd


def yaml_val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}: {json.dumps(x, ensure_ascii=False)}" for k, x in v.items()) + "}"
    return str(v)


def patch_entry(text: str, name: str, upd: dict) -> str:
    lines = text.splitlines(keepends=True)
    start = next(i for i, l in enumerate(lines) if re.match(rf"\s*- name: {re.escape(name)}\s*$", l))
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"\s*- name: ", lines[j]) or re.match(r"\S", lines[j])), len(lines))
    indent = re.match(r"(\s*)-", lines[start]).group(1) + "  "
    for k, v in upd.items():
        pat = re.compile(rf"^{indent}{re.escape(k)}:.*$")
        idx = next((j for j in range(start + 1, end) if pat.match(lines[j].rstrip("\n"))), None)
        new = f"{indent}{k}: {yaml_val(v)}\n"
        if idx is None:
            lines.insert(end, new)
            end += 1
        else:
            lines[idx] = new
    return "".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in SLOTS:
        ap.add_argument(f"--{k}", dest=k)
    ap.add_argument("--config", default=str(common.CONFIG))
    a = ap.parse_args()
    cfg = common.load_config(a.config)
    text = Path(a.config).read_text(encoding="utf-8")
    changed = False
    for slot, name in SLOTS.items():
        repo = getattr(a, slot)
        if not repo:
            continue
        entry = next(m for m in cfg["models"] if m["name"] == name)
        print(f"🔎 {name} ← {repo}")
        updates = inspect_repo(repo, entry)
        if entry["kind"] == "embedding":
            known = next((m for m in cfg["models"] if m["kind"] == "embedding" and not m.get("is_bilge") and m["path"] == repo), None)
            if known:
                for key in ("query_kwargs", "doc_kwargs"):
                    if key in known:
                        updates[key] = known[key]
                updates["trust_remote_code"] = bool(known.get("trust_remote_code"))
                print(f"  Katalogdaki {known['name']} embedding ayarları kullanılıyor.")
            else:
                updates["trust_remote_code"] = True
                if not updates["query_kwargs"] or not updates["doc_kwargs"]:
                    print("  ⚠ Sorgu veya doküman prompt'u eksik. Model kartını kontrol et.")
        text = patch_entry(text, name, updates)
        changed = True
    if changed:
        yaml.safe_load(text)
        Path(a.config).write_text(text, encoding="utf-8")
        print(f"✅ {a.config} güncellendi.")
    else:
        print("Hiç repo verilmedi.")


if __name__ == "__main__":
    main()
