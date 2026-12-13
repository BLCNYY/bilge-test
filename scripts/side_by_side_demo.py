#!/usr/bin/env python
"""İki modele aynı prompt'u verip terminalde iki sütunda stream eder (Reels kaydı için).

24 GB'da iki 27B model aynı anda belleğe sığmaz. Bu yüzden varsayılan mod `replay`:
modeller sırayla (ekran dışında) çalıştırılır, her token'ın gerçek zaman damgası kaydedilir,
sonra iki sütun AYNI ANDA, gerçek hızlarıyla oynatılır. Yani ekrandaki hız farkı gerçektir.
`--live` ile önce sol, sonra sağ model canlı akar (bekleme yok ama eşzamanlı değil).

Örnekler:
  uv run scripts/side_by_side_demo.py Bilge-1B-base gemma-3-1b-pt --prompt-id deyim_01
  uv run scripts/side_by_side_demo.py Bilge-gemma3-27B-it gemma-3-27b-it -p "Bana İstanbul'u 3 cümlede anlat."
  uv run scripts/side_by_side_demo.py Bilge-gemma3-27B-translate translategemma-27b-it --set translation_en_tr --prompt-id en_tr_05
"""
from __future__ import annotations

import argparse
from contextlib import closing
import gc
import sys
import termios
import time
import tty
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from rich.console import Console  # noqa: E402
from rich.layout import Layout  # noqa: E402
from rich.live import Live  # noqa: E402
from rich.panel import Panel  # noqa: E402
from rich.text import Text  # noqa: E402

BILGE = "#ff3b47"
OTHER = "#5aa9ff"


def find_model(cfg, name, prompt_set):
    ms = [m for m in cfg["models"] if m["name"] == name and m["kind"] != "embedding"]
    if not ms:
        sys.exit(f"Model bulunamadı: {name}")
    m = next((m for m in ms if prompt_set in cfg["groups"][m["group"]].get("prompt_sets", [])), ms[0])
    if not common.is_ready(m):
        sys.exit(f"{name} henüz TBD. Önce release_day.sh ile repo adını ver.")
    if m.get("backend") != "mlx":
        sys.exit(f"{name}: terminal demosu için MLX modeli gerekir.")
    return m


def gen_tokens(m, row, cfg, max_tokens):
    """Üretim zamanını, o ana kadarki görünür metni ve token sayısını döndürür."""
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler

    model, tok = load(common.resolve_mlx_path(m))
    prompt, stops = common.build_prompt(m, tok, row, cfg)
    start, text = time.perf_counter(), ""
    sampler = make_sampler(temp=float(cfg["defaults"].get("temperature", 0.0)))
    mx.random.seed(int(cfg["defaults"].get("seed", 42)))
    with closing(stream_generate(model, tok, prompt, max_tokens=max_tokens, sampler=sampler)) as stream:
        for r in stream:
            elapsed = time.perf_counter() - start
            text += r.text
            hit = common.stop_position(text, stops)
            if hit is not None:
                yield elapsed, text[:hit], r.generation_tokens
                break
            pending = max((n for stop in stops for n in range(1, len(stop)) if text.endswith(stop[:n])), default=0)
            visible = text[:-pending] if pending and r.finish_reason is None else text
            yield elapsed, visible, r.generation_tokens
    del model
    gc.collect()
    mx.clear_cache()


def column(m, text, n_tok, elapsed, done, ttft):
    color = BILGE if m.get("is_bilge") else OTHER
    tps = (n_tok - 1) / max(elapsed - (ttft or 0), 1e-6) if n_tok > 1 else 0.0
    title = Text.assemble((" ★ " if m.get("is_bilge") else " ", color), (m["name"], f"bold {color}"), " ")
    status = "✓" if done else "●"
    sub = Text(f" {status}  {n_tok} token · {tps:5.1f} tok/s · {elapsed:4.1f}s ", style="dim")
    body = Text(text.lstrip(), style="white")
    if not done:
        body.append("▌", style=color)
    return Panel(body, title=title, subtitle=sub, border_style=color, padding=(1, 2))


def render(cfg_prompt, left, right, finished=False):
    lay = Layout()
    lay.split_column(Layout(name="q", size=5), Layout(name="cols"))
    lay["q"].update(Panel(Text(cfg_prompt, style="bold"), title="Prompt", border_style="grey50", padding=(0, 2)))
    lay["cols"].split_row(Layout(left), Layout(right))
    if finished:
        lay.add_split(Layout(Text("Çıkmak için Enter", style="dim"), size=1))
    return lay


def wait_for_enter():
    fd = sys.stdin.fileno()
    previous = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        while (key := sys.stdin.read(1)) and key not in "\r\n":
            pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, previous)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("left")
    ap.add_argument("right")
    ap.add_argument("-p", "--prompt", help="Serbest prompt")
    ap.add_argument("--set", default="turkish_general")
    ap.add_argument("--prompt-id")
    ap.add_argument("--max-tokens", type=int, default=300)
    ap.add_argument("--live", action="store_true", help="Sırayla canlı akış (replay yerine)")
    ap.add_argument("--speed", type=float, default=1.0, help="Replay hız çarpanı (1.0 = gerçek)")
    a = ap.parse_args()
    if a.speed <= 0 or a.max_tokens <= 0:
        ap.error("--speed ve --max-tokens pozitif olmalı.")

    cfg = common.load_config()
    L, R = find_model(cfg, a.left, a.set), find_model(cfg, a.right, a.set)
    if a.prompt:
        row = {"id": "custom", "prompt": a.prompt}
    else:
        rows = common.load_prompt_set(a.set)
        row = next((r for r in rows if r["id"] == a.prompt_id), None) if a.prompt_id else rows[0]
        if row is None:
            ap.error(f"{a.set} içinde prompt bulunamadı: {a.prompt_id}")
    shown = common.user_text(row) if "prompt" in row else row["source"]
    con = Console()
    interactive = con.is_terminal and sys.stdin.isatty()
    state = {k: {"text": "", "n_tok": 0, "elapsed": 0.0, "done": False, "ttft": None} for k in "LR"}

    def frame(finished=False):
        return render(shown, column(L, **state["L"]), column(R, **state["R"]), finished)

    def accept(key, event):
        elapsed, text, tokens = event
        s = state[key]
        if s["ttft"] is None:
            s["ttft"] = elapsed
        s.update(text=text, n_tok=tokens, elapsed=elapsed)

    pair = (("L", L), ("R", R))
    traces = {}
    if not a.live:
        with con.status("[bold]Modeller çalıştırılıyor (kayıt)…") as status:
            for key, m in pair:
                status.update(Text(f"{m['name']} üretiyor…", style="bold"))
                traces[key] = list(gen_tokens(m, row, cfg, a.max_tokens))
        if interactive:
            con.input("[dim]Hazır. Kaydı başlatıp [bold]Enter[/]'a bas…[/]")

    with Live(frame(), console=con, auto_refresh=False, screen=interactive) as live:
        if a.live:
            for key, m in pair:
                for event in gen_tokens(m, row, cfg, a.max_tokens):
                    accept(key, event)
                    live.update(frame(), refresh=interactive)
                state[key]["done"] = True
                live.update(frame(), refresh=interactive)
        else:
            idx = dict.fromkeys("LR", 0)
            start = time.perf_counter()
            while not all(s["done"] for s in state.values()):
                now = (time.perf_counter() - start) * a.speed if interactive else float("inf")
                for key, trace in traces.items():
                    while idx[key] < len(trace) and trace[idx[key]][0] <= now:
                        accept(key, trace[idx[key]])
                        idx[key] += 1
                    state[key]["done"] = idx[key] == len(trace)
                live.update(frame(), refresh=interactive)
                if interactive:
                    time.sleep(1 / 30)
        live.update(frame(finished=interactive), refresh=interactive)
        if interactive:
            wait_for_enter()


if __name__ == "__main__":
    main()
