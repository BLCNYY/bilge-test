#!/usr/bin/env python
"""Config'teki modelleri indirir; `convert: true` olanları MLX'e dönüştürür (quant'a göre).

  uv run scripts/download_models.py --dry-run          # sadece liste + boyut
  uv run scripts/download_models.py                    # hazır olan her şey
  uv run scripts/download_models.py --bilge-only       # yayın günü
  uv run scripts/download_models.py --groups base_1b --delete-source
"""
from __future__ import annotations

import argparse
from contextlib import nullcontext
from fnmatch import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common  # noqa: E402
from xet_resume import use_resumable_xet  # noqa: E402
from filelock import FileLock  # noqa: E402
from huggingface_hub import HfApi, constants, snapshot_download  # noqa: E402
from huggingface_hub.file_download import repo_folder_name  # noqa: E402

SKIP = ["*.onnx", "onnx/*", "openvino/*", "*.gguf", "*.h5", "*.msgpack", "*.ot", "tf_model*", "flax_model*", "coreml/*", "*.mlpackage/*"]


def allow_skip(files: list[str]) -> list[str]:
    skip = list(SKIP)
    if any(f.endswith(".safetensors") for f in files):
        skip += ["*.bin", "*.pt", "*.pth"]
    return skip


def converted(path: Path) -> bool:
    if not (path / "config.json").is_file():
        return False
    index = path / "model.safetensors.index.json"
    if index.is_file():
        try:
            shards = set(json.loads(index.read_text())["weight_map"].values())
        except (ValueError, KeyError, AttributeError, TypeError):
            return False
        return bool(shards) and all((path / shard).is_file() for shard in shards)
    return (path / "model.safetensors").is_file()


@dataclass
class Download:
    model: dict
    repo: str
    size: int
    action: str
    skip: list[str]


def make_plan(models, api):
    seen, plan, failures = set(), [], 0
    for m in models:
        ollama = m.get("backend") == "ollama"
        out = common.ROOT / m["path"] if m.get("convert") else None
        repo = m["source_repo"] if out or ollama else m["path"]
        key = (repo, m["path"] if out or ollama else None)
        if key in seen:
            continue
        seen.add(key)
        try:
            info = api.model_info(repo, files_metadata=True)
            files = {s.rfilename: (s.size or 0) for s in info.siblings}
            skip = allow_skip(list(files))
            gated = f" [GATED: {info.gated}]" if info.gated else ""
            if ollama:
                tag = re.escape(m["path"].rsplit(":", 1)[-1])
                gguf = re.compile(rf"(?:^|[._-]){tag}(?:-\d{{5}}-of-\d{{5}})?\.gguf$", re.I)
                size = sum(n for path, n in files.items() if gguf.search(path))
                if not size:
                    raise ValueError(f"GGUF boyutu belirlenemedi: {m['path']}")
                action = f"ollama pull {m['path']}"
            elif out and converted(out):
                size, action = 0, "hazır (dönüştürülmüş)"
            else:
                size = sum(n for path, n in files.items() if not any(fnmatch(path, p) for p in skip))
                action = f"indir+dönüştür → {m['path']}" if out else "indir"
            plan.append(Download(m, repo, size, action + gated, skip))
        except Exception as exc:
            print(f"✖ {repo}: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            failures += 1
    return plan, failures


def set_transfer(workdir: Path | None, blob_dir: Path | None):
    if workdir:
        pending = workdir / "transfer.tmp"
        pending.write_text(str(blob_dir) if blob_dir else "", encoding="utf-8")
        pending.replace(workdir / "transfer")


def q_bits(quant: str | None):
    if not quant or quant in ("bf16", "fp16"):
        return None
    return int(str(quant).replace("bit", ""))


def fetch(item: Download, cache: Path, workdir: Path | None) -> str:
    blobs = cache / repo_folder_name(repo_id=item.repo, repo_type="model") / "blobs"
    print(f"\n⬇ {item.repo}", flush=True)
    set_transfer(workdir, blobs)
    try:
        with use_resumable_xet(workdir):
            return snapshot_download(item.repo, cache_dir=cache, ignore_patterns=item.skip)
    finally:
        set_transfer(workdir, None)


def fetch_embedding_code(item: Download, local: str):
    if not item.model.get("trust_remote_code"):
        return
    repos = set()
    for name in ("config.json", "tokenizer_config.json"):
        path = Path(local) / name
        if path.is_file():
            for value in (json.loads(path.read_text()).get("auto_map") or {}).values():
                for ref in [value] if isinstance(value, str) else value or []:
                    if isinstance(ref, str) and "--" in ref:
                        repos.add(ref.split("--", 1)[0])
    api = HfApi()
    for repo in sorted(repos - {item.repo}):
        info = api.model_info(repo, files_metadata=True)
        code = [file for file in info.siblings if file.rfilename.endswith(".py")]
        if not code or any(file.size is None for file in code) or sum(file.size for file in code) > 10_000_000:
            raise ValueError(f"Embedding kodu eksik veya beklenenden büyük: {repo}")
        print(f"   Embedding kodu → {repo}", flush=True)
        snapshot_download(repo, allow_patterns="*.py")


def convert_model(item: Download, cache: Path, workdir: Path | None):
    m = item.model
    out = common.ROOT / m["path"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(out.parent / f".{out.name}.lock")):
        if converted(out):
            return
        if out.exists() or out.is_symlink():
            raise FileExistsError(f"Eksik veya farklı bir model klasörü var: {out}")
        local = fetch(item, cache, workdir)
        from mlx_lm import convert

        bits = q_bits(m.get("quant"))
        print(f"🔧 MLX dönüştürme → {out} ({m.get('quant')})", flush=True)
        temp = Path(tempfile.mkdtemp(prefix=f".{out.name}-", dir=out.parent))
        staging = temp / "model"
        try:
            convert(local, mlx_path=str(staging), quantize=bits is not None, q_bits=bits,
                    q_group_size=64 if bits else None, dtype="bfloat16" if bits is None else None)
            if not converted(staging):
                raise RuntimeError("MLX dönüşümünde ağırlık dosyaları eksik.")
            staging.rename(out)
        except BaseException:
            print(f"   Tamamlanmayan dönüşüm alanı korundu: {temp}", flush=True)
            raise
        temp.rmdir()


def execute_plan(plan, delete_source, workdir):
    failures = 0
    for item in plan:
        if item.size == 0:
            continue
        try:
            if item.model.get("backend") == "ollama":
                print(f"\n⬇ {item.action}", flush=True)
                subprocess.run(["ollama", "pull", item.model["path"]], check=True)
            elif item.model.get("convert"):
                cache = Path(constants.HF_HUB_CACHE)
                if delete_source:
                    cache = workdir / repo_folder_name(repo_id=item.repo, repo_type="model")
                convert_model(item, cache, workdir)
                if delete_source and cache.exists():
                    print(f"   Dönüşüm kaynağı temizleniyor: {cache}", flush=True)
                    shutil.rmtree(cache)
            else:
                local = fetch(item, Path(constants.HF_HUB_CACHE), workdir)
                if item.model["kind"] == "embedding":
                    fetch_embedding_code(item, local)
        except Exception as exc:
            print(f"✖ {item.repo}: {type(exc).__name__}: {exc}", file=sys.stderr, flush=True)
            failures += 1
    return failures


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(common.CONFIG))
    ap.add_argument("--groups", nargs="*")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--bilge-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--delete-source", action="store_true", help="Bu koşunun geçici dönüşüm kaynağını dönüşümden sonra temizle")
    ap.add_argument("--watchdog-dir", type=Path, help=argparse.SUPPRESS)
    a = ap.parse_args()

    cfg = common.load_config(a.config)
    models = common.select_models(cfg, a.groups, a.models, bilge_only=a.bilge_only)
    plan, failures = make_plan(models, HfApi())
    print(f"{'Model':<30} {'Repo':<48} {'Boyut':>9}  İşlem")
    for item in plan:
        print(f"{item.model['name']:<30} {item.repo:<48} {item.size/1e9:7.1f}GB  {item.action}")
    print(f"{'':<30} {'TOPLAM İNDİRME':<48} {sum(item.size for item in plan)/1e9:7.1f}GB", flush=True)
    if a.dry_run:
        return int(bool(failures))

    temporary = (tempfile.TemporaryDirectory(prefix="bilge-download-")
                 if a.delete_source and not a.watchdog_dir else nullcontext(a.watchdog_dir))
    with temporary as directory:
        workdir = Path(directory) if directory else None
        try:
            failures += execute_plan(plan, a.delete_source, workdir)
        finally:
            if directory and not a.watchdog_dir:
                print(f"   Geçici indirme alanı temizleniyor: {directory}", flush=True)
    print(f"\nİndirme tamamlandı. Hata sayısı: {failures}")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
