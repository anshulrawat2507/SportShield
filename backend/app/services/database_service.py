import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import DATA_DIR

DB_PATH = DATA_DIR / "database.sqlite"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS assets (
                asset_id TEXT PRIMARY KEY,
                record_json TEXT NOT NULL,
                fingerprint_json TEXT NOT NULL,
                file_path TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS detections (
                result_id TEXT PRIMARY KEY,
                record_json TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                report_id TEXT PRIMARY KEY,
                asset_id TEXT NOT NULL,
                record_json TEXT NOT NULL
            )
            """
        )


def save_asset(record: Dict[str, Any], fingerprint: Dict[str, Any], file_path: str) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO assets(asset_id, record_json, fingerprint_json, file_path) VALUES(?,?,?,?)",
            (record["asset_id"], json.dumps(record), json.dumps(fingerprint), file_path),
        )


def list_assets() -> List[Dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute("SELECT record_json FROM assets ORDER BY json_extract(record_json, '$.created_at') DESC").fetchall()
    return [json.loads(row["record_json"]) for row in rows]


def get_asset(asset_id: str) -> Optional[Dict[str, Any]]:
    init_db()
    with _connect() as conn:
        row = conn.execute("SELECT record_json, fingerprint_json, file_path FROM assets WHERE asset_id=?", (asset_id,)).fetchone()
    if not row:
        return None
    record = json.loads(row["record_json"])
    record["_fingerprint"] = json.loads(row["fingerprint_json"])
    record["_file_path"] = row["file_path"]
    return record


def list_asset_internal() -> List[Dict[str, Any]]:
    return [get_asset(asset["asset_id"]) for asset in list_assets() if get_asset(asset["asset_id"])]


def save_detections(records: List[Dict[str, Any]]) -> None:
    init_db()
    with _connect() as conn:
        conn.execute("DELETE FROM detections")
        for record in records:
            conn.execute(
                "INSERT OR REPLACE INTO detections(result_id, record_json) VALUES(?,?)",
                (record["result_id"], json.dumps(record)),
            )


def list_detections() -> List[Dict[str, Any]]:
    init_db()
    with _connect() as conn:
        rows = conn.execute("SELECT record_json FROM detections ORDER BY json_extract(record_json, '$.final_confidence') DESC").fetchall()
    return [json.loads(row["record_json"]) for row in rows]


def get_detection(result_id: str) -> Optional[Dict[str, Any]]:
    for record in list_detections():
        if record["result_id"] == result_id:
            return record
    return None


def save_report(report: Dict[str, Any]) -> None:
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO reports(report_id, asset_id, record_json) VALUES(?,?,?)",
            (report["report_id"], report["asset_id"], json.dumps(report)),
        )


def data_file_url(path: str) -> str:
    return f"/media/{Path(path).name}"
