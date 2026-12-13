#!/usr/bin/env python
"""Sonuçları model bazında yan yana gösteren Markdown + HTML rapor üretir.

  uv run scripts/compare_report.py                 # results/latest
  uv run scripts/compare_report.py --run-dir results/runs/20261211-1215-release
  uv run scripts/compare_report.py --baseline-run <öncelikli-koşu> <diğer-koşu>
Çıktılar: <run-dir>/report.md ve <run-dir>/report.html
"""
from __future__ import annotations

import argparse
import html
import json
import statistics as st
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from run_embedding import metrics  # noqa: E402


RESULT_INFORMED_QUERIES = ("q03", "q04", "q24", "q33", "q37", "q45")
SUBSET_NOTE = "Sonuçlar görülerek değiştirilen sorgular hariç: " + ", ".join(RESULT_INFORMED_QUERIES) + "."
EMBEDDING_METRICS = ("recall@5", "mrr", "hit@1", "ndcg@10")


def load(run_dir: Path):
    gen = []
    p = run_dir / "generation.jsonl"
    if p.exists():
        gen = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
    emb = json.loads((run_dir / "embedding.json").read_text()) if (run_dir / "embedding.json").exists() else []
    return gen, emb


def embedding_subset(run_dir: Path, emb):
    rankings_path = run_dir / "embedding_rankings.jsonl"
    queries_path = common.ROOT / "embedding" / "queries.jsonl"
    if not emb or not rankings_path.is_file() or not queries_path.is_file():
        return []
    query_rows = [json.loads(line) for line in queries_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    queries = {q["id"]: q for q in query_rows}
    if len(queries) != 50 or not set(RESULT_INFORMED_QUERIES) <= queries.keys():
        return []
    retained = [q for q in queries.values() if q["id"] not in RESULT_INFORMED_QUERIES]
    corpus_size = sum(1 for _ in queries_path.with_name("corpus").glob("*.txt"))
    by_model = defaultdict(list)
    for line in rankings_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            by_model[row["model"]].append(row)

    results = []
    for model in emb:
        rows = by_model[model["model"]]
        by_id = {row["query_id"]: row for row in rows}
        if model.get("error") or len(rows) != len(queries) or by_id.keys() != queries.keys():
            continue
        if any(by_id[qid].get("query") != q["query"] or by_id[qid].get("relevant") != q["relevant"]
               for qid, q in queries.items()):
            continue
        rank_lists = []
        for query in retained:
            positions = by_id[query["id"]].get("relevant_ranks", {})
            if (not positions or positions.keys() != set(query["relevant"])
                    or any(type(rank) is not int or not 1 <= rank <= corpus_size for rank in positions.values())
                    or len(set(positions.values())) != len(positions)):
                break
            # The metrics only inspect relevant documents. Keep their absolute ranks.
            ranked = [None] * max(positions.values())
            for doc, rank in positions.items():
                ranked[rank - 1] = doc
            rank_lists.append(ranked)
        if len(rank_lists) == len(retained):
            results.append({"model": model["model"], "is_bilge": model.get("is_bilge"),
                            **metrics(rank_lists, retained)})
    return sorted(results, key=lambda row: -row["mrr"])


def merge_baselines(run_dir, gen, emb, baseline_dirs):
    """Select a single source per group/model, in order of precedence."""
    sources = {(row["group"], row["model"]): run_dir for row in gen}
    sources.update({("embedding", row["model"]): run_dir for row in emb})
    subset = embedding_subset(run_dir, emb)
    for baseline_dir in baseline_dirs:
        old_gen, old_emb = load(baseline_dir)
        if not old_gen and not old_emb:
            raise ValueError(f"Referans koşusunda sonuç yok: {baseline_dir}")
        selected_gen = [
            row for row in old_gen
            if not row.get("is_bilge") and (row["group"], row["model"]) not in sources
        ]
        selected_emb = [
            row for row in old_emb
            if not row.get("is_bilge") and ("embedding", row["model"]) not in sources
        ]
        gen.extend(selected_gen)
        emb.extend(selected_emb)
        sources.update({(row["group"], row["model"]): baseline_dir for row in selected_gen})
        sources.update({("embedding", row["model"]): baseline_dir for row in selected_emb})
        subset.extend(embedding_subset(baseline_dir, selected_emb))
    subset.sort(key=lambda row: -row["mrr"])
    return subset, sources


def source_label(run_dir):
    return str(run_dir.relative_to(common.ROOT)) if run_dir.is_relative_to(common.ROOT) else run_dir.name


def summarize(gen):
    by = defaultdict(list)
    for r in gen:
        by[(r["group"], r["model"])].append(r)
    out = OrderedDict()
    for (g, m), rows in by.items():
        ok = [r for r in rows if not r.get("error")]
        f = lambda k: [r[k] for r in ok if r.get(k) is not None]
        out[(g, m)] = {
            "group": g, "model": m, "is_bilge": rows[0].get("is_bilge"), "quant": rows[0].get("quant"), "n": len(ok),
            "errors": [r["error"] for r in rows if r.get("error")],
            "ttft": st.median(f("ttft_s")) if f("ttft_s") else None,
            "tps": st.median(f("tok_per_s")) if f("tok_per_s") else None,
            "peak": max(f("peak_mem_gb")) if f("peak_mem_gb") else None,
            "tokens": sum(f("gen_tokens")) if f("gen_tokens") else 0,
        }
    return out


def fmt(x, d=2, suf=""):
    return "—" if x is None else f"{x:.{d}f}{suf}"


def group_title(cfg, g):
    return cfg["groups"].get(g, {}).get("title", g)


# ─────────────────────────── Markdown ───────────────────────────

def to_markdown(cfg, gen, emb, summ, run_dir, emb_subset=(), sources=None):
    L = [f"# Bilge Karşılaştırma Raporu", f"_Koşu: `{run_dir.name}`_", ""]
    groups = list(OrderedDict.fromkeys(r["group"] for r in gen))
    if sources:
        L += ["## Kaynak koşular", "", "| Grup | Model | Kaynak koşu |", "|---|---|---|"]
        for (group, model), source in sources.items():
            L.append(f"| {group} | {model} | `{source_label(source)}` |")
        L.append("")
    if gen:
        L += ["## Performans özeti", "", "| Grup | Model | Quant | Prompt | TTFT (medyan) | tok/s (medyan) | Peak bellek | Hata |",
              "|---|---|---|---|---|---|---|---|"]
        for s in summ.values():
            name = f"**{s['model']}** ⭐" if s["is_bilge"] else s["model"]
            L.append(f"| {s['group']} | {name} | {s['quant'] or ''} | {s['n']} | {fmt(s['ttft'],2,' s')} | {fmt(s['tps'],1)} | "
                     f"{fmt(s['peak'],1,' GB')} | {'; '.join(e[:80] for e in s['errors']) or ''} |")
        L.append("")
    if emb:
        L += ["## Embedding", "", "| Model | Recall@5 | MRR | Hit@1 | nDCG@10 | dok/s | sorgu ms | boyut | Hata |", "|---|---|---|---|---|---|---|---|---|"]
        for e in sorted(emb, key=lambda e: -(e.get("mrr") or -1)):
            name = f"**{e['model']}** ⭐" if e.get("is_bilge") else e["model"]
            L.append(f"| {name} | {fmt(e.get('recall@5'),3)} | {fmt(e.get('mrr'),3)} | {fmt(e.get('hit@1'),3)} | {fmt(e.get('ndcg@10'),3)} | "
                     f"{fmt(e.get('docs_per_s'),1)} | {fmt(e.get('query_ms'),1)} | {e.get('dim','—')} | {e.get('error') or ''} |")
        L.append("")
    if emb_subset:
        L += ["### Embedding · 44 sorgu", "", SUBSET_NOTE, "",
              "| Model | Recall@5 | MRR | Hit@1 | nDCG@10 |", "|---|---|---|---|---|"]
        for row in emb_subset:
            name = f"**{row['model']}** ⭐" if row.get("is_bilge") else row["model"]
            L.append(f"| {name} | " + " | ".join(fmt(row[key], 4) for key in EMBEDDING_METRICS) + " |")
        L.append("")
    for g in groups:
        L += [f"## {group_title(cfg, g)}", ""]
        rows = [r for r in gen if r["group"] == g and not r.get("error")]
        prompts = OrderedDict()
        for r in rows:
            prompts.setdefault((r["prompt_set"], r["prompt_id"], r["prompt"]), []).append(r)
        for (ps, pid, _), rs in prompts.items():
            r0 = rs[0]
            L += [f"### `{pid}` · {r0.get('category','')}", "", f"> {r0['prompt']}", ""]
            if r0.get("expected"):
                L.append(f"**Beklenen:** {r0['expected']}  ")
            if r0.get("eval_note"):
                L.append(f"**Değerlendirme:** {r0['eval_note']}")
            L.append("")
            for r in rs:
                tag = " ⭐" if r.get("is_bilge") else ""
                L += [f"**{r['model']}{tag}** — {fmt(r.get('tok_per_s'),1)} tok/s, TTFT {fmt(r.get('ttft_s'),2)} s", "",
                      "```text", (r.get("response") or "").strip() or "(boş)", "```", ""]
            L += ["---", ""]
    return "\n".join(L)


# ─────────────────────────── HTML ───────────────────────────

CSS = """
:root{--bg:#0b0d12;--card:#141821;--line:#232a36;--txt:#e7ebf2;--mut:#8b95a7;--acc:#e30a17;--acc2:#ff5a66;--good:#3ddc97}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.55 -apple-system,BlinkMacSystemFont,"SF Pro Text",Inter,sans-serif}
header{padding:28px 40px;border-bottom:1px solid var(--line);display:flex;align-items:baseline;gap:16px}
header h1{margin:0;font-size:26px;letter-spacing:-.02em}header h1 b{color:var(--acc2)}header span{color:var(--mut)}
nav{position:sticky;top:0;z-index:5;background:rgba(11,13,18,.92);backdrop-filter:blur(8px);padding:10px 40px;border-bottom:1px solid var(--line);display:flex;gap:8px;flex-wrap:wrap}
nav a{color:var(--txt);text-decoration:none;padding:6px 12px;border:1px solid var(--line);border-radius:999px;font-size:13px}nav a:hover{border-color:var(--acc2)}
main{padding:24px 40px;max-width:1500px;margin:auto}h2{margin:36px 0 14px;font-size:21px}
table{border-collapse:collapse;width:100%;background:var(--card);border-radius:12px;overflow:hidden;font-size:14px}
th,td{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left}th{color:var(--mut);font-weight:600;font-size:12px;text-transform:uppercase;letter-spacing:.04em}
tr.bilge td{background:rgba(227,10,23,.10)}tr.bilge td:first-child{box-shadow:inset 3px 0 var(--acc)}
.num{font-variant-numeric:tabular-nums}.best{color:var(--good);font-weight:700}
.prompt{background:var(--card);border:1px solid var(--line);border-radius:14px;margin:18px 0;overflow:hidden}
.prompt>.q{padding:16px 20px;border-bottom:1px solid var(--line)}
.q .id{font:12px ui-monospace,Menlo,monospace;color:var(--mut)}.q .text{font-size:17px;font-weight:600;margin:6px 0}
.q .exp{color:var(--mut);font-size:13px}.q .exp b{color:var(--txt)}
.answers{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr))}
.ans{padding:14px 20px;border-right:1px solid var(--line);border-top:1px solid var(--line)}
.ans.bilge{background:linear-gradient(180deg,rgba(227,10,23,.12),transparent 60%)}
.ans h4{margin:0 0 4px;font-size:14px;display:flex;justify-content:space-between;gap:8px}
.ans h4 .stats{color:var(--mut);font-weight:400;font-size:12px;font-variant-numeric:tabular-nums}
.ans.bilge h4 .name{color:var(--acc2)}.ans pre{white-space:pre-wrap;word-wrap:break-word;margin:6px 0 0;font:14px/1.55 -apple-system,Inter,sans-serif;color:#d7dce6}
.badge{display:inline-block;background:var(--acc);color:#fff;border-radius:6px;padding:0 6px;font-size:11px;margin-left:6px;vertical-align:middle}
.err{color:#ff8a8a}
"""


def to_html(cfg, gen, emb, summ, run_dir, emb_subset=(), sources=None):
    e = html.escape
    groups = list(OrderedDict.fromkeys(r["group"] for r in gen))
    H = [f"<!doctype html><html lang='tr'><meta charset='utf-8'><title>Bilge Karşılaştırma</title><style>{CSS}</style>",
         f"<header><h1><b>Bilge</b> Karşılaştırma Raporu</h1><span>{e(run_dir.name)}</span></header><nav>"]
    if gen:
        H.append("<a href='#perf'>Performans</a>")
    if emb:
        H.append("<a href='#emb'>Embedding</a>")
    if sources:
        H.append("<a href='#sources'>Kaynak koşular</a>")
    H += [f"<a href='#{e(g)}'>{e(group_title(cfg, g))}</a>" for g in groups] + ["</nav><main>"]

    if gen:
        H.append("<h2 id='perf'>Performans özeti</h2><table><tr><th>Grup</th><th>Model</th><th>Quant</th><th>Prompt</th>"
                 "<th>TTFT medyan</th><th>tok/s medyan</th><th>Peak bellek</th><th>Hata</th></tr>")
        for s in summ.values():
            b = "<span class='badge'>BİLGE</span>" if s["is_bilge"] else ""
            H.append(f"<tr class='{'bilge' if s['is_bilge'] else ''}'><td>{e(s['group'])}</td><td>{e(s['model'])}{b}</td><td>{e(str(s['quant'] or ''))}</td>"
                     f"<td class='num'>{s['n']}</td><td class='num'>{fmt(s['ttft'],2,' s')}</td><td class='num'>{fmt(s['tps'],1)}</td>"
                     f"<td class='num'>{fmt(s['peak'],1,' GB')}</td><td class='err'>{e('; '.join(x[:120] for x in s['errors']))}</td></tr>")
        H.append("</table>")
    if emb:
        ok = [x for x in emb if not x.get("error")]
        best = {k: max((x[k] for x in ok), default=None) for k in ["recall@5", "mrr", "hit@1", "ndcg@10", "docs_per_s"]}
        H.append("<h2 id='emb'>Embedding · Türkçe erişim</h2><table><tr><th>Model</th><th>Recall@5</th><th>MRR</th><th>Hit@1</th>"
                 "<th>nDCG@10</th><th>dok/s</th><th>sorgu ms</th><th>boyut</th><th>Hata</th></tr>")
        for x in sorted(emb, key=lambda x: -(x.get("mrr") or -1)):
            c = lambda k, d=3: f"<td class='num {'best' if x.get(k) is not None and x.get(k) == best.get(k) else ''}'>{fmt(x.get(k), d)}</td>"
            b = "<span class='badge'>BİLGE</span>" if x.get("is_bilge") else ""
            H.append(f"<tr class='{'bilge' if x.get('is_bilge') else ''}'><td>{e(x['model'])}{b}</td>{c('recall@5')}{c('mrr')}{c('hit@1')}{c('ndcg@10')}"
                     f"{c('docs_per_s',1)}<td class='num'>{fmt(x.get('query_ms'),1)}</td><td class='num'>{e(str(x.get('dim','—')))}</td><td class='err'>{e(x.get('error') or '')}</td></tr>")
        H.append("</table>")

    if emb_subset:
        H += ["<h3>Embedding · 44 sorgu</h3>", f"<p>{e(SUBSET_NOTE)}</p>",
              "<table><tr><th>Model</th><th>Recall@5</th><th>MRR</th><th>Hit@1</th><th>nDCG@10</th></tr>"]
        for row in emb_subset:
            badge = "<span class='badge'>BİLGE</span>" if row.get("is_bilge") else ""
            style = "bilge" if row.get("is_bilge") else ""
            cells = "".join(f"<td class='num'>{fmt(row[key], 4)}</td>" for key in EMBEDDING_METRICS)
            H.append(f"<tr class='{style}'><td>{e(row['model'])}{badge}</td>{cells}</tr>")
        H.append("</table>")

    if sources:
        H.append("<h2 id='sources'>Kaynak koşular</h2><table><tr><th>Grup</th><th>Model</th><th>Kaynak koşu</th></tr>")
        for (group, model), source in sources.items():
            H.append(f"<tr><td>{e(group)}</td><td>{e(model)}</td><td><code>{e(source_label(source))}</code></td></tr>")
        H.append("</table>")

    for g in groups:
        H.append(f"<h2 id='{e(g)}'>{e(group_title(cfg, g))}</h2>")
        prompts = OrderedDict()
        for r in gen:
            if r["group"] == g and not r.get("error"):
                prompts.setdefault((r["prompt_set"], r["prompt_id"], r["prompt"]), []).append(r)
        for (ps, pid, _), rs in prompts.items():
            r0 = rs[0]
            rs = sorted(rs, key=lambda r: not r.get("is_bilge"))  # Bilge solda
            H.append(f"<section class='prompt'><div class='q'><div class='id'>{e(ps)} · {e(pid)} · {e(r0.get('category',''))}</div>"
                     f"<div class='text'>{e(r0['prompt'])}</div>")
            if r0.get("expected"):
                H.append(f"<div class='exp'><b>Beklenen:</b> {e(r0['expected'])}</div>")
            if r0.get("eval_note"):
                H.append(f"<div class='exp'><b>Not:</b> {e(r0['eval_note'])}</div>")
            H.append("</div><div class='answers'>")
            for r in rs:
                H.append(f"<div class='ans {'bilge' if r.get('is_bilge') else ''}'><h4><span class='name'>{e(r['model'])}</span>"
                         f"<span class='stats'>{fmt(r.get('tok_per_s'),1)} tok/s · TTFT {fmt(r.get('ttft_s'),2)} s</span></h4>"
                         f"<pre>{e((r.get('response') or '').strip() or '(boş)')}</pre></div>")
            H.append("</div></section>")
    H.append("</main></html>")
    return "\n".join(H)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", default=str(common.RESULTS / "latest"))
    ap.add_argument("--config", default=str(common.CONFIG))
    ap.add_argument("--baseline-run", nargs="+", action="extend", default=[], type=Path, metavar="DIR",
                    help="Rakip koşuları; aynı grup ve model için listedeki ilk kaynak kullanılır.")
    a = ap.parse_args()
    run_dir = Path(a.run_dir).resolve()
    cfg = common.load_config(a.config)
    gen, emb = load(run_dir)
    if not gen and not emb:
        sys.exit(f"{run_dir} içinde sonuç yok.")
    if a.baseline_run:
        try:
            emb_subset, sources = merge_baselines(run_dir, gen, emb, [p.resolve() for p in a.baseline_run])
        except (OSError, ValueError) as error:
            ap.error(str(error))
    else:
        emb_subset, sources = embedding_subset(run_dir, emb), None
    summ = summarize(gen)
    (run_dir / "report.md").write_text(to_markdown(cfg, gen, emb, summ, run_dir, emb_subset, sources), encoding="utf-8")
    (run_dir / "report.html").write_text(to_html(cfg, gen, emb, summ, run_dir, emb_subset, sources), encoding="utf-8")
    print(f"✅ {run_dir/'report.md'}\n✅ {run_dir/'report.html'}")


if __name__ == "__main__":
    main()
