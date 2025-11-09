# app/utils/files.py
from pathlib import Path
from fastapi import UploadFile

async def save_upload(upload: UploadFile, dest: Path, chunk_size: int = 1024 * 1024):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        while True:
            chunk = await upload.read(chunk_size)
            if not chunk:
                break
            f.write(chunk)
