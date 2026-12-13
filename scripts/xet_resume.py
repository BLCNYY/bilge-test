"""Watchdog yeniden başlattığında büyük Xet dosyalarının yazılmış kısmını korur."""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import file_digest
from pathlib import Path
import re
import time

from huggingface_hub import file_download


def resume(incomplete: Path, state: Path, size: int, digest: str, data, headers: dict):
    from hf_xet import XetFileInfo
    from huggingface_hub.utils._xet import get_xet_session, refresh_xet_connection_info, xet_headers_without_auth

    partial = incomplete.with_name(f"{digest}.{state.name}.incomplete")
    start = partial.stat().st_size if partial.exists() else 0
    if start:
        print(f"   Xet devam ediyor: {start/1e6:.0f}/{size/1e6:.0f} MB", flush=True)
    if start < size:
        connection = refresh_xet_connection_info(file_data=data, headers=headers)
        with get_xet_session().new_download_stream_group(
            endpoint=connection.endpoint,
            token=connection.access_token,
            token_expiry_unix_secs=connection.expiration_unix_epoch,
            token_refresh_url=data.refresh_route,
            token_refresh_headers=headers,
            custom_headers=xet_headers_without_auth(headers),
        ) as group, partial.open("ab", buffering=0) as out:
            for chunk in group.download_stream(XetFileInfo(data.file_hash, size), start=start):
                out.write(chunk)

    if partial.stat().st_size != size:
        raise OSError(f"Xet aktarımı eksik: {partial.stat().st_size}/{size} bayt")
    with partial.open("rb") as f:
        checksum = file_digest(f, "sha256").hexdigest()
    if checksum != digest:
        quarantined = partial.with_name(f"{partial.name}.{time.time_ns()}.checksum-failed")
        partial.rename(quarantined)
        print(f"   Doğrulanamayan geçici Xet dosyası korundu: {quarantined}", flush=True)
        raise ValueError("Xet dosyasının SHA-256 değeri eşleşmedi")
    partial.replace(incomplete)


@contextmanager
def use_resumable_xet(workdir: Path | None):
    if workdir is None:
        yield
        return

    original = file_download.xet_get

    def download(**kwargs):
        incomplete = kwargs["incomplete_path"]
        digest = incomplete.name.split(".", 1)[0]
        size = kwargs.get("expected_size") or 0
        if size < 1_000_000_000 or not re.fullmatch(r"[0-9a-f]{64}", digest):
            return original(**kwargs)
        try:
            resume(incomplete, workdir, size, digest, kwargs["xet_file_data"], kwargs["headers"])
        except Exception as exc:
            print(f"   Xet aralık aktarımı başarısız ({type(exc).__name__}: {exc}). Standart Xet deneniyor.", flush=True)
            return original(**kwargs)

    file_download.xet_get = download
    try:
        yield
    finally:
        file_download.xet_get = original
