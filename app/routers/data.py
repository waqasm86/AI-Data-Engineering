# app/routers/data.py

from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from ..config import settings
from ..db.clickhouse import ch_exec, ch_query
from ..utils.files import save_upload


router = APIRouter(prefix="/data", tags=["data"])

# you hardcoded this in the original, keeping it:
UPLOAD_DIR = Path("/media/waqasm86/External2/seaweedfs/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/")
def data_root():
    return {
        "message": "Data endpoints",
        "endpoints": ["/data/upload-csv", "/data/list-files"],
    }


@router.post("/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    # 1) more forgiving CSV check
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    target_path = UPLOAD_DIR / file.filename

    # 2) write in chunks → low RAM
    with target_path.open("wb") as f:
        while True:
            chunk = await file.read(1024 * 1024)  # 1 MB
            if not chunk:
                break
            f.write(chunk)

    # 3) best-effort insert into ClickHouse
    insert_sql = f"""
    INSERT INTO ingested_files (filename, stored_path, rows)
    VALUES ('{file.filename}', '{target_path}', 0)
    """
    try:
        ch_exec(insert_sql)
    except Exception as e:
        # don't break upload if CH is down
        print("ClickHouse insert failed:", e)

    return {
        "filename": file.filename,
        "stored_path": str(target_path),
        "message": "uploaded",
    }


@router.get("/list-files")
def list_files():
    """
    Try ClickHouse first; if it fails, list from filesystem.
    """
    try:
        rows_tsv = ch_query(
            "SELECT filename, stored_path, rows, created_at "
            "FROM ingested_files ORDER BY created_at DESC"
        )
        lines = [r for r in rows_tsv.strip().split("\n") if r]
        files = []
        for line in lines:
            parts = line.split("\t")
            files.append(
                {
                    "filename": parts[0],
                    "stored_path": parts[1],
                    "rows": int(parts[2]),
                    "created_at": parts[3],
                }
            )
        return {"source": "clickhouse", "files": files}
    except Exception as e:
        # fallback: just show what's on disk
        files = []
        for p in UPLOAD_DIR.glob("*.csv"):
            files.append({"filename": p.name, "stored_path": str(p)})
        return {"source": "filesystem", "files": files}
