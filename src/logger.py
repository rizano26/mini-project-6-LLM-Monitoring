import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import settings


def query_hash(query: str) -> str:
    digest = hashlib.sha256(query.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def write_log(event: dict[str, Any], path: Path | None = None) -> None:
    # Menentukan target path (default ke settings.app_log_path)
    log_path = path or settings.app_log_path
    
    # Memastikan direktori tempat file log berada sudah dibuat
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Menyuntikkan timestamp ke dalam event jika belum ada
    if "timestamp" not in event:
        event["timestamp"] = datetime.now(timezone.utc).isoformat()
        
    # TODO(STAGE 2): Append one JSON object per request to logs/app.jsonl.
    # Membuka file dengan mode "a" (append) agar log tidak menimpa data sebelumnya
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")