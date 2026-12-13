"""Ortak yardımcılar: config okuma, model seçimi, prompt setleri, prompt formatlama."""
from __future__ import annotations

import datetime as dt
import json
import os
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "models.yaml"
RESULTS = ROOT / "results"

PROMPT_SET_FILES = {
    "turkish_general": ROOT / "prompts" / "turkish_general.jsonl",
    "translation_en_tr": ROOT / "prompts" / "translation_en_tr.jsonl",
    "translation_tr_en": ROOT / "prompts" / "translation_tr_en.jsonl",
}

LANG_NAMES = {"tr": ("Turkish", "Türkçe"), "en": ("English", "İngilizce")}
COMPLETION_STOPS = ["\nSoru:", "\n\nSoru", "\nQuestion:", "<end_of_turn>", "<|endoftext|>", "<|im_end|>"]


def load_config(path: str | os.PathLike | None = None) -> dict:
    with open(path or CONFIG, encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_ready(m: dict) -> bool:
    return str(m.get("path", "TBD")).upper() != "TBD" and str(m.get("source_repo", "TBD")).upper() != "TBD"


def select_models(cfg: dict, groups=None, names=None, kinds=None, include_tbd=False, bilge_only=False):
    out = []
    for m in cfg["models"]:
        if groups and m["group"] not in groups:
            continue
        if names and m["name"] not in names:
            continue
        if kinds and m["kind"] not in kinds:
            continue
        if bilge_only and not m.get("is_bilge"):
            continue
        if not include_tbd and not is_ready(m):
            continue
        out.append(m)
    return out


def resolve_path(m: dict) -> str:
    """Yerel klasörse mutlak yola çevir, değilse HF repo id'sini döndür."""
    p = m["path"]
    local = ROOT / p
    if p.startswith(("models/", "./", "/")) or local.exists():
        return str(local if not p.startswith("/") else Path(p))
    return p


def resolve_mlx_path(m: dict) -> str:
    from mlx_lm.utils import hf_repo_to_path

    path = resolve_path(m)
    if Path(path).is_absolute():
        if not (Path(path) / "config.json").is_file():
            raise FileNotFoundError(f"Yerel model hazır değil: {path}")
        return path
    return str(hf_repo_to_path(path))


def load_prompt_set(name: str, limit: int | None = None) -> list[dict]:
    rows = [json.loads(l) for l in open(PROMPT_SET_FILES[name], encoding="utf-8") if l.strip()]
    return rows[:limit] if limit else rows


def few_shot_prefix(cfg: dict) -> str:
    p = ROOT / cfg["defaults"].get("few_shot_file", "prompts/few_shot_tr.txt")
    return p.read_text(encoding="utf-8").rstrip() + "\n\n"


# ─────────────── Prompt formatlama ───────────────

def translation_instruction(row: dict) -> str:
    src_en, src_tr = LANG_NAMES[row["source_lang"]]
    tgt_en, tgt_tr = LANG_NAMES[row["target_lang"]]
    if row["target_lang"] == "tr":
        return f"Aşağıdaki {src_tr} metni {tgt_tr}'ye çevir. Sadece çeviriyi yaz, açıklama ekleme.\n\n{row['source']}"
    return f"Translate the following {src_en} text into {tgt_en}. Output only the translation, no explanations.\n\n{row['source']}"


def user_text(row: dict) -> str:
    return row["prompt"] if "prompt" in row else translation_instruction(row)


def build_prompt(m: dict, tokenizer, row: dict, cfg: dict) -> tuple[str, list[str]]:
    """Model türüne göre (completion/chat/translategemma) metin prompt'u ve stop dizilerini döndürür."""
    style = m.get("prompt_style", "chat")
    if style == "completion":
        if "prompt" in row:
            return few_shot_prefix(cfg) + f"Soru: {row['prompt']}\nCevap:", COMPLETION_STOPS
        # base model çeviri: basit few-shot
        s, t = row["source_lang"], row["target_lang"]
        shots = {
            ("en", "tr"): [("Good morning, how are you?", "Günaydın, nasılsın?"), ("The museum opens at nine.", "Müze dokuzda açılıyor.")],
            ("tr", "en"): [("Günaydın, nasılsın?", "Good morning, how are you?"), ("Müze dokuzda açılıyor.", "The museum opens at nine.")],
        }[(s, t)]
        S, T = LANG_NAMES[s][0], LANG_NAMES[t][0]
        txt = "".join(f"{S}: {a}\n{T}: {b}\n\n" for a, b in shots) + f"{S}: {row['source']}\n{T}:"
        return txt, ["\n\n", f"\n{S}:"] + COMPLETION_STOPS

    kwargs = dict(m.get("chat_template_kwargs") or {})
    if style == "translategemma" and "source" in row:
        msgs = [{"role": "user", "content": [{"type": "text", "source_lang_code": row["source_lang"],
                                              "target_lang_code": row["target_lang"], "text": row["source"]}]}]
    elif style == "translategemma":
        # TranslateGemma şablonu serbest soru kabul etmez → genel sorularda düz metin kullan
        msgs = [{"role": "user", "content": [{"type": "text", "source_lang_code": "tr", "target_lang_code": "tr", "text": row["prompt"]}]}]
    elif style == "bilge_translate" and "source" in row:
        # BILGEM-AI/Bilge-gemma3-27b-translate model kartındaki resmî istem biçimi
        msgs = [{"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": f"Translate the following segment into {LANG_NAMES[row['target_lang']][0]}, "
                                            f"without additional explanation.\n\n{row['source']}"}]
    else:
        msgs = [{"role": "user", "content": user_text(row)}]
    try:
        text = tokenizer.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False, **kwargs)
    except TypeError:
        text = tokenizer.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
    # TranslateGemma'nın bazı MLX checkpoint'leri bu işareti EOS yerine metin olarak üretir.
    stops = ["<end_of_turn>"] if style == "translategemma" else []
    return text, stops


def stop_position(text: str, stops: list[str]) -> int | None:
    return min((pos for stop in stops if (pos := text.find(stop)) >= 0), default=None)


def new_run_dir(tag: str | None = None) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    runs = RESULTS / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    d = Path(tempfile.mkdtemp(prefix=stamp + (f"-{tag}-" if tag else "-"), dir=runs))
    latest = RESULTS / "latest"
    pending = RESULTS / f".latest-{d.name}"
    pending.symlink_to(d.relative_to(RESULTS))
    pending.replace(latest)
    return d


def get_run_dir(arg: str | None, create_tag: str | None = None) -> Path:
    if arg:
        p = Path(arg)
        p = p if p.is_absolute() else ROOT / p
        p.mkdir(parents=True, exist_ok=True)
        return p
    return new_run_dir(create_tag)
