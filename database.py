import os
import sqlite3
from pathlib import Path


def _tentukan_db_path() -> Path:
    storage_dir = (
        os.environ.get("FLET_APP_STORAGE_DATA")
        or os.environ.get("FLET_APP_STORAGE_TEMP")
        or ""
    ).strip()
    base_dir = Path(storage_dir) if storage_dir else Path(__file__).resolve().parent
    base_dir.mkdir(parents=True, exist_ok=True)
    return base_dir / "smartstudy.db"


DB_PATH = _tentukan_db_path()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS riwayat_soal (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jenjang TEXT NOT NULL,
                mapel TEXT NOT NULL,
                tingkat TEXT NOT NULL,
                pertanyaan TEXT NOT NULL,
                jawaban TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()


def simpan_riwayat(
    jenjang: str, mapel: str, tingkat: str, pertanyaan: str, jawaban: str
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO riwayat_soal (jenjang, mapel, tingkat, pertanyaan, jawaban)
            VALUES (?, ?, ?, ?, ?)
            """,
            (jenjang, mapel, tingkat, pertanyaan, jawaban),
        )
        conn.commit()
        return int(cursor.lastrowid or 0)


def ambil_riwayat(limit: int = 20) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, jenjang, mapel, tingkat, pertanyaan, jawaban, created_at
            FROM riwayat_soal
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
