import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "smartstudy.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db():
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


def simpan_riwayat(jenjang: str, mapel: str, tingkat: str, pertanyaan: str, jawaban: str) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO riwayat_soal (jenjang, mapel, tingkat, pertanyaan, jawaban)
            VALUES (?, ?, ?, ?, ?)
            """,
            (jenjang, mapel, tingkat, pertanyaan, jawaban),
        )
        conn.commit()
        return cursor.lastrowid


def ambil_riwayat(limit: int = 20):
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
