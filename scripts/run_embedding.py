#!/usr/bin/env python
"""Embedding modelleriyle Türkçe corpus'u indeksler; Recall@5, MRR, Hit@1, nDCG@10 ve encode hızını ölçer.

Örnekler:
  uv run scripts/run_embedding.py
  uv run scripts/run_embedding.py --models Bilge-embedding-1B multilingual-e5-large
Çıktılar: <run-dir>/embedding.json, embedding.csv, embedding_rankings.jsonl
"""
from __future__ import annotations

import argparse
import csv
import gc
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402


def load_corpus():
    d = common.ROOT / "embedding" / "corpus"
    ids = sorted(p.stem for p in d.glob("*.txt"))
    texts = [(d / f"{i}.txt").read_text(encoding="utf-8").strip() for i in ids]
    qs = [json.loads(l) for l in open(common.ROOT / "embedding" / "queries.jsonl", encoding="utf-8") if l.strip()]
    available = set(ids)
    query_ids = set()
    if not texts or not qs or any(not text for text in texts):
        raise ValueError("Corpus ve sorgu listesi boş olmamalı, dokümanlar metin içermeli.")
    for q in qs:
        relevant = q["relevant"]
        if q["id"] in query_ids:
            raise ValueError(f"Yinelenen sorgu kimliği: {q['id']}")
        if not q["query"].strip() or not relevant or len(relevant) != len(set(relevant)) or set(relevant) - available:
            raise ValueError(f"Geçersiz sorgu veya doküman etiketi: {q['id']}")
        query_ids.add(q["id"])
    return ids, texts, qs


def metrics(rank_lists, qs, k=5):
    rec, mrr, hit1, ndcg = [], [], [], []
    for ranked, q in zip(rank_lists, qs):
        rel = set(q["relevant"])
        rec.append(len(rel & set(ranked[:k])) / len(rel))
        rr = next((1 / (i + 1) for i, d in enumerate(ranked) if d in rel), 0.0)
        mrr.append(rr)
        hit1.append(1.0 if ranked[0] in rel else 0.0)
        dcg = sum(1 / math.log2(i + 2) for i, d in enumerate(ranked[:10]) if d in rel)
        idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), 10)))
        ndcg.append(dcg / idcg)
    n = len(qs)
    return {"recall@5": round(sum(rec) / n, 4), "mrr": round(sum(mrr) / n, 4),
            "hit@1": round(sum(hit1) / n, 4), "ndcg@10": round(sum(ndcg) / n, 4)}


def load_embedding_model(path, **kwargs):
    from sentence_transformers import SentenceTransformer

    if path != "jinaai/jina-embeddings-v3":
        return SentenceTransformer(path, **kwargs)

    from transformers.dynamic_module_utils import get_class_from_dynamic_module

    ref = "jinaai/xlm-roberta-flash-implementation--modeling_lora.XLMRobertaLoRA"
    wrapper = get_class_from_dynamic_module(ref, path, local_files_only=True)
    original = wrapper.__init__

    def init(self, *args, **kwargs):
        original(self, *args, **kwargs)
        # Eski Jina LoRA sarmalayıcısı Transformers 5'in model metadata'sını hazırlamıyor.
        if not hasattr(self, "all_tied_weights_keys"):
            self.post_init()

    wrapper.__init__ = init
    try:
        return SentenceTransformer(path, **kwargs)
    finally:
        wrapper.__init__ = original


def run_model(m, ids, texts, qs, device, batch_size):
    import torch

    kw = {"device": device, "trust_remote_code": bool(m.get("trust_remote_code")), "local_files_only": True}
    if device != "cpu":
        kw["model_kwargs"] = {"dtype": torch.float16}
    t0 = time.perf_counter()
    model = load_embedding_model(common.resolve_path(m), **kw)
    load_s = time.perf_counter() - t0

    dkw, qkw = dict(m.get("doc_kwargs") or {}), dict(m.get("query_kwargs") or {})
    model.encode(texts[:2], batch_size=2, **dkw)  # ısınma
    if device == "mps":
        torch.mps.synchronize()
    t0 = time.perf_counter()
    D = model.encode(texts, batch_size=batch_size, normalize_embeddings=True, convert_to_tensor=True, **dkw)
    if device == "mps":
        torch.mps.synchronize()
    doc_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    Q = model.encode([q["query"] for q in qs], batch_size=batch_size, normalize_embeddings=True, convert_to_tensor=True, **qkw)
    if device == "mps":
        torch.mps.synchronize()
    q_s = time.perf_counter() - t0
    S = (Q.float() @ D.float().T).cpu()
    if not torch.isfinite(S).all():
        raise ValueError(f"{device} üzerinde sonlu olmayan embedding benzerlik puanı üretildi.")
    ranks = [[ids[j] for j in S[i].argsort(descending=True).tolist()] for i in range(len(qs))]
    res = {"model": m["name"], "is_bilge": bool(m.get("is_bilge")), "path": m["path"], "dim": int(D.shape[1]),
           **metrics(ranks, qs), "docs_per_s": round(len(texts) / doc_s, 1), "corpus_encode_s": round(doc_s, 2),
           "query_ms": round(q_s / len(qs) * 1000, 1), "load_s": round(load_s, 1), "device": device, "error": None}
    doc_indices = {doc: index for index, doc in enumerate(ids)}
    per_q = []
    for i, (query, ranked) in enumerate(zip(qs, ranks)):
        positions = {doc: rank for rank, doc in enumerate(ranked, 1)}
        per_q.append({"model": m["name"], "query_id": query["id"], "query": query["query"],
                      "relevant": query["relevant"], "top5": ranked[:5], "top10": ranked[:10],
                      "scores": [round(float(S[i][doc_indices[doc]]), 4) for doc in ranked[:5]],
                      "relevant_ranks": {doc: positions[doc] for doc in query["relevant"]}})
    del model, D, Q
    gc.collect()
    if device == "mps":
        torch.mps.empty_cache()
    return res, per_q


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(common.CONFIG))
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--run-dir")
    ap.add_argument("--device", default=None, help="mps | cpu (varsayılan: mps varsa mps)")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--bilge-only", action="store_true")
    a = ap.parse_args()

    import torch
    device = a.device or ("mps" if torch.backends.mps.is_available() else "cpu")
    cfg = common.load_config(a.config)
    models = common.select_models(cfg, names=a.models, kinds=["embedding"], bilge_only=a.bilge_only)
    if not models:
        print("Çalıştırılacak embedding modeli yok (Bilge girdileri TBD olabilir).")
        return
    run_dir = common.get_run_dir(a.run_dir, "emb")
    ids, texts, qs = load_corpus()
    print(f"📁 {run_dir}  |  {len(texts)} doküman, {len(qs)} sorgu, cihaz={device}\n")

    out_json = run_dir / "embedding.json"
    results = json.loads(out_json.read_text()) if out_json.exists() else []
    selected = {m["name"] for m in models}
    results = [r for r in results if r["model"] not in selected]
    rankings = run_dir / "embedding_rankings.jsonl"
    previous = rankings.read_text(encoding="utf-8").splitlines() if rankings.exists() else []
    with rankings.open("w", encoding="utf-8") as rf:
        for line in previous:
            if line.strip() and json.loads(line)["model"] not in selected:
                rf.write(line + "\n")
        for m in models:
            print(f"▶ {m['name']} ({m['path']})", flush=True)
            try:
                res, per_q = run_model(m, ids, texts, qs, device, a.batch_size)
                for p in per_q:
                    rf.write(json.dumps(p, ensure_ascii=False) + "\n")
                rf.flush()
                print(f"   Recall@5={res['recall@5']:.3f}  MRR={res['mrr']:.3f}  Hit@1={res['hit@1']:.3f}  "
                      f"{res['docs_per_s']} dok/s  dim={res['dim']}\n", flush=True)
            except Exception as e:  # bir model patlasa da devam et
                import traceback
                traceback.print_exc()
                res = {"model": m["name"], "is_bilge": bool(m.get("is_bilge")), "path": m["path"], "error": f"{type(e).__name__}: {e}"[:500]}
                print(f"   ✖ HATA: {res['error']}\n", flush=True)
            results.append(res)
            out_json.write_text(json.dumps(results, ensure_ascii=False, indent=1))

    keys = ["model", "recall@5", "mrr", "hit@1", "ndcg@10", "docs_per_s", "corpus_encode_s", "query_ms", "dim", "load_s", "device", "error"]
    with open(run_dir / "embedding.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        w.writerows(results)
    print(f"✅ {out_json}")


if __name__ == "__main__":
    main()
