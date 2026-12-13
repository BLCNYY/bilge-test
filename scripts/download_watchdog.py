"""Hugging Face aktarımı durursa bu komutun indiricisini yeniden başlatır."""
from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from huggingface_hub.constants import HF_XET_CACHE

XET_BYTES = re.compile(rb"Concurrency control for download:.*?observed bytes sent so far = (\d+)")


def disk_bytes(directory: Path) -> int:
    total = 0
    try:
        for path in directory.iterdir():
            try:
                stat = path.stat()
            except FileNotFoundError:
                continue
            total += stat.st_blocks * 512 if path.name.endswith(".incomplete") else stat.st_size
    except FileNotFoundError:
        pass
    return total


class XetProgress:
    def __init__(self, pid: int):
        self.logs = Path(HF_XET_CACHE) / "logs"
        self.pid = pid
        self.path = None
        self.offset = self.last = self.total = 0

    def read(self) -> int:
        if self.path is None:
            self.path = next(self.logs.glob(f"xet_*_{self.pid}.log"), None)
        if self.path is None:
            return self.total
        try:
            with self.path.open("rb") as f:
                f.seek(self.offset)
                chunk = f.read()
        except FileNotFoundError:
            return self.total
        end = chunk.rfind(b"\n") + 1
        self.offset += end
        for match in XET_BYTES.finditer(chunk, 0, end):
            value = int(match[1])
            self.total += value - self.last if value >= self.last else value
            self.last = value
        return self.total


def stalled(child, status: Path, stall_secs: float, minimum: int) -> str | None:
    xet = XetProgress(child.pid)
    current = None
    baseline = (0, 0)
    last_progress = time.monotonic()
    while True:
        try:
            child.wait(timeout=min(5, stall_secs / 3))
            return None
        except subprocess.TimeoutExpired:
            pass
        blob_dir = status.read_text(encoding="utf-8").strip()
        if not blob_dir:
            current = None
            continue
        now = time.monotonic()
        progress = (disk_bytes(Path(blob_dir)), xet.read())
        if blob_dir != current or any(value - before >= minimum for value, before in zip(progress, baseline)):
            current, baseline, last_progress = blob_dir, progress, now
        elif now - last_progress >= stall_secs:
            return blob_dir


def stop(child):
    if child.poll() is not None:
        return
    try:
        os.killpg(child.pid, signal.SIGTERM)
        child.wait(timeout=5)
    except ProcessLookupError:
        pass
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()


def main(args):
    downloader = Path(__file__).with_name("download_models.py")
    cmd = [sys.executable, str(downloader), *args]
    if any(arg in args for arg in ("--dry-run", "--help", "-h")):
        return subprocess.call(cmd)
    stall_secs = float(os.environ.get("STALL_SECS", 60))
    minimum = int(float(os.environ.get("MIN_MB", 5)) * 1e6)
    restarts = int(os.environ.get("MAX_RESTARTS", 5))
    if stall_secs <= 0 or minimum <= 0 or restarts < 0:
        sys.exit("STALL_SECS ve MIN_MB pozitif, MAX_RESTARTS sıfır veya pozitif olmalı.")

    temp = tempfile.mkdtemp(prefix="bilge-watchdog-")
    completed = False
    try:
        status = Path(temp) / "transfer"
        attempts: dict[str, int] = {}
        while True:
            status.write_text("")
            child = subprocess.Popen([*cmd, "--watchdog-dir", temp], start_new_session=True)
            try:
                blocked = stalled(child, status, stall_secs, minimum)
                if blocked is None:
                    completed = child.returncode == 0
                    return child.returncode if child.returncode >= 0 else 128 - child.returncode
                attempt = attempts.get(blocked, 0)
                repo = Path(blocked).parent.name.removeprefix("models--").replace("--", "/", 1)
                if attempt == restarts:
                    print(f"✖ [watchdog] {repo}: {restarts} yeniden başlatmadan sonra ilerleme yok.", flush=True)
                    return 1
                attempts[blocked] = attempt + 1
                print(f"⚠ [watchdog] {repo}: {stall_secs:g} sn boyunca {minimum/1e6:g} MB ilerleme yok. "
                      f"İndirici yeniden başlatılıyor ({attempt + 1}/{restarts}).", flush=True)
            finally:
                stop(child)
    finally:
        if completed:
            print(f"   Geçici watchdog alanı temizleniyor: {temp}", flush=True)
            shutil.rmtree(temp)
        else:
            print(f"   Tamamlanmayan watchdog alanı korundu: {temp}", flush=True)


if __name__ == "__main__":
    def on_terminate(signum, frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, on_terminate)
    sys.exit(main(sys.argv[1:]))
