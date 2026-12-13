#!/usr/bin/env python
"""Config'teki seçili modelleri sırayla yükleyip prompt setlerini çalıştırır.

Her model ayrı bir alt süreçte (subprocess) çalışır: Metal bellek hatası süreci öldürse bile
hata kaydedilir ve sıradaki modele geçilir.

Örnekler:
  uv run scripts/run_generation.py                          # hazır olan tüm üretim modelleri
  uv run scripts/run_generation.py --groups base_1b it_27b
  uv run scripts/run_generation.py --models Bilge-1B-base gemma-3-1b-pt --limit 3
  uv run scripts/run_generation.py --run-dir results/runs/xyz   # mevcut koşuya ekle

Çıktılar: <run-dir>/generation.jsonl ve generation.csv
"""
from __future__ import annotations

import argparse
from contextlib import closing
import csv
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402

CSV_FIELDS = ["model", "group", "kind", "quant", "prompt_set", "prompt_id", "category", "ttft_s", "tok_per_s",
              "prompt_tps", "gen_tokens", "prompt_tokens", "total_s", "peak_mem_gb", "finish_reason", "error", "response"]


# ─────────────────────────── worker (tek model) ───────────────────────────

def _mlx_worker(m: dict, cfg: dict, sets: list[str], limit: int | None, max_tokens: int, out_path: Path):
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler

    path = common.resolve_mlx_path(m)
    t0 = time.perf_counter()
    model, tok = load(path)
    load_s = time.perf_counter() - t0
    sampler = make_sampler(temp=float(cfg["defaults"].get("temperature", 0.0)))
    mx.random.seed(int(cfg["defaults"].get("seed", 42)))
    print(f"   yüklendi ({load_s:.1f}s), aktif bellek {mx.get_active_memory()/1e9:.1f} GB", flush=True)

    with open(out_path, "a", encoding="utf-8") as out:
        for set_name in sets:
            rows = common.load_prompt_set(set_name, limit)
            for i, row in enumerate(rows, 1):
                prompt, stops = common.build_prompt(m, tok, row, cfg)
                mx.reset_peak_memory()
                text, ttft, last, hit = "", None, None, None
                start = time.perf_counter()
                with closing(stream_generate(model, tok, prompt, max_tokens=max_tokens, sampler=sampler)) as stream:
                    for r in stream:
                        if ttft is None:
                            ttft = time.perf_counter() - start
                        text += r.text
                        last = r
                        hit = common.stop_position(text, stops)
                        if hit is not None:
                            text = text[:hit]
                            break
                total = time.perf_counter() - start
                rec = base_record(m, set_name, row)
                rec.update(
                    response=text.strip(), ttft_s=round(ttft or 0, 3),
                    tok_per_s=round(last.generation_tps, 2) if last else None,
                    prompt_tps=round(last.prompt_tps, 1) if last else None,
                    gen_tokens=last.generation_tokens if last else 0,
                    prompt_tokens=last.prompt_tokens if last else 0,
                    total_s=round(total, 2),
                    peak_mem_gb=round(mx.get_peak_memory() / 1e9, 2),
                    finish_reason="stop_seq" if hit is not None else (last.finish_reason if last else None),
                    load_s=round(load_s, 1), error=None,
                )
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"   [{set_name} {i}/{len(rows)}] {row['id']:<12} ttft={rec['ttft_s']:.2f}s "
                      f"{rec['tok_per_s'] or 0:.1f} tok/s  mem={rec['peak_mem_gb']} GB", flush=True)


def _ollama_worker(m: dict, cfg: dict, sets: list[str], limit: int | None, max_tokens: int, out_path: Path):
    """GGUF/Ollama yedek backend'i. `path` = Ollama model adı (örn. hf.co/kullanici/repo:Q4_K_M)."""
    import urllib.request

    url = "http://127.0.0.1:11434/api/generate"
    with open(out_path, "a", encoding="utf-8") as out:
        for set_name in sets:
            for row in common.load_prompt_set(set_name, limit):
                if m.get("prompt_style") == "completion":
                    prompt, raw = common.few_shot_prefix(cfg) + f"Soru: {common.user_text(row)}\nCevap:", True
                else:
                    prompt, raw = common.user_text(row), False
                body = {"model": m["path"], "prompt": prompt, "raw": raw, "stream": True,
                        "options": {"temperature": cfg["defaults"].get("temperature", 0.0), "num_predict": max_tokens,
                                    "stop": common.COMPLETION_STOPS if raw else []}}
                req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
                start, ttft, text, final = time.perf_counter(), None, "", {}
                with urllib.request.urlopen(req, timeout=900) as resp:
                    for line in resp:
                        d = json.loads(line)
                        if ttft is None and d.get("response"):
                            ttft = time.perf_counter() - start
                        text += d.get("response", "")
                        if d.get("done"):
                            final = d
                rec = base_record(m, set_name, row)
                ev, evd = final.get("eval_count", 0), final.get("eval_duration", 1)
                rec.update(response=text.strip(), ttft_s=round(ttft or 0, 3), tok_per_s=round(ev / (evd / 1e9), 2) if evd else None,
                           prompt_tps=None, gen_tokens=ev, prompt_tokens=final.get("prompt_eval_count"),
                           total_s=round(time.perf_counter() - start, 2), peak_mem_gb=None,
                           finish_reason=final.get("done_reason"), error=None)
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                out.flush()
                print(f"   {row['id']:<12} {rec['tok_per_s']} tok/s", flush=True)


def base_record(m, set_name, row):
    return {"model": m["name"], "group": m["group"], "kind": m["kind"], "quant": m.get("quant"),
            "backend": m.get("backend"), "is_bilge": bool(m.get("is_bilge")), "prompt_set": set_name,
            "prompt_id": row["id"], "category": row.get("category", set_name),
            "prompt": row.get("prompt", row.get("source", "")),
            "expected": row.get("expected") or row.get("reference"), "eval_note": row.get("eval_note")}


def worker_main(a):
    cfg = common.load_config(a.config)
    m = next(x for x in cfg["models"] if x["name"] == a.worker and x["group"] == a.worker_group)
    fn = _ollama_worker if m.get("backend") == "ollama" else _mlx_worker
    fn(m, cfg, a.sets, a.limit, a.max_tokens, Path(a.out))


# ─────────────────────────── orchestrator ───────────────────────────

def write_csv(jsonl: Path):
    rows = [json.loads(l) for l in open(jsonl, encoding="utf-8") if l.strip()]
    with open(jsonl.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return len(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(common.CONFIG))
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--models", nargs="*", help="Model adları (config'teki name)")
    ap.add_argument("--sets", nargs="*", help="Prompt setleri (varsayılan: grubun prompt_sets'i)")
    ap.add_argument("--limit", type=int, help="Her setten ilk N prompt (hızlı test)")
    ap.add_argument("--max-tokens", type=int)
    ap.add_argument("--run-dir")
    ap.add_argument("--bilge-only", action="store_true")
    ap.add_argument("--worker", help=argparse.SUPPRESS)
    ap.add_argument("--worker-group", help=argparse.SUPPRESS)
    ap.add_argument("--out", help=argparse.SUPPRESS)
    a = ap.parse_args()

    if a.worker:
        return worker_main(a)

    cfg = common.load_config(a.config)
    models = [m for m in common.select_models(cfg, a.groups, a.models, bilge_only=a.bilge_only) if m["kind"] != "embedding"]
    skipped = [m["name"] for m in common.select_models(cfg, a.groups, a.models, include_tbd=True) if not common.is_ready(m) and m["kind"] != "embedding"]
    if skipped:
        print(f"⏭  TBD olduğu için atlanan: {', '.join(skipped)}")
    if not models:
        print("Çalıştırılacak model yok.")
        return
    run_dir = common.get_run_dir(a.run_dir, "gen")
    out = run_dir / "generation.jsonl"
    default_max_tokens = cfg["defaults"].get("max_tokens", 400)
    print(f"📁 {run_dir}\n")

    model_timings = []
    group_times = {}
    for m in models:
        group_settings = cfg["groups"][m["group"]]
        sets = a.sets or group_settings.get("prompt_sets", ["turkish_general"])
        max_tokens = a.max_tokens or group_settings.get("max_tokens", default_max_tokens)
        print(f"▶ {m['name']}  [{m['group']}]  {m['path']}  sets={sets}", flush=True)
        cmd = [sys.executable, __file__, "--config", a.config, "--worker", m["name"], "--worker-group", m["group"],
               "--out", str(out), "--max-tokens", str(m.get("max_tokens", max_tokens)), "--sets", *sets]
        if a.limit:
            cmd += ["--limit", str(a.limit)]
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
        elapsed = time.perf_counter() - t0
        group = m["group"]
        group_times[group] = group_times.get(group, 0.0) + elapsed
        model_timings.append({"model": m["name"], "group": group, "elapsed_s": round(elapsed, 2),
                              "returncode": proc.returncode})
        if proc.returncode != 0:
            err = (proc.stderr or "").strip().splitlines()
            msg = next((l for l in reversed(err) if l.strip() and not l.startswith(" ")), f"exit {proc.returncode}")
            if proc.returncode < 0:
                msg = f"süreç sinyal {-proc.returncode} ile sonlandı. {msg}"
            print(f"   ✖ HATA: {msg[:300]}", flush=True)
            with (run_dir / "errors.log").open("a", encoding="utf-8") as f:
                f.write(f"### {m['name']} ({m['group']})\n{msg}\n{proc.stderr}\n")
            rec = base_record(m, ",".join(sets), {"id": "__model_error__"})
            rec.update(error=msg[:1000], response="", total_s=round(elapsed, 2))
            with open(out, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        else:
            print(f"   ✔ bitti ({elapsed:.1f}s)\n", flush=True)

    n = write_csv(out)
    (run_dir / "generation_timing.json").write_text(json.dumps({
        "models": model_timings, "groups_s": {group: round(seconds, 2) for group, seconds in group_times.items()},
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n✅ {n} kayıt → {out} ve {out.with_suffix('.csv')}")


if __name__ == "__main__":
    main()
