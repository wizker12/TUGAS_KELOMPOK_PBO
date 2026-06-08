"""
repositories/tweet_repository.py
==================================
Repository Pattern untuk pengelolaan data Tweet ke SQLite.

Konsep OOP:
    - Encapsulation  : detail koneksi database disembunyikan
    - Single Responsibility (SOLID): class ini HANYA mengurus akses data
"""

import sqlite3
from datetime import datetime
from typing import List, Optional
from models.tweet import Tweet


class TweetRepository:
    """
    Repository untuk menyimpan dan mengambil Tweet dari SQLite database.

    Repository Pattern memisahkan:
        - Business Logic (ada di Service Layer)
        - Data Access Logic (ada di sini)

    Manfaat: jika ingin ganti database ke MySQL/PostgreSQL,
    cukup ubah class ini, tanpa menyentuh Service.
    """

    def __init__(self, db_path: str = "tweets.db"):
        self.__conn = sqlite3.connect(db_path)   # Encapsulation: private
        self.__db_path = db_path
        self.__create_table()

    def __create_table(self):
        """Buat tabel tweets jika belum ada (private method)."""
        self.__conn.execute("""
            CREATE TABLE IF NOT EXISTS tweets (
                tweet_id      TEXT PRIMARY KEY,
                text          TEXT NOT NULL,
                created_at    TEXT,
                user_location TEXT DEFAULT ''
            )
        """)
        self.__conn.commit()

    # ── CRUD Operations ──────────────────────────────────────────────────────

    def save(self, tweet: Tweet) -> None:
        """Simpan tweet ke database. Jika sudah ada, update (upsert)."""
        self.__conn.execute(
            "INSERT OR REPLACE INTO tweets VALUES (?, ?, ?, ?)",
            (tweet.tweet_id, tweet.text,
             tweet.created_at.isoformat(), tweet.user_location)
        )
        self.__conn.commit()

    def save_batch(self, tweets: List[Tweet]) -> int:
        """Simpan banyak tweet sekaligus. Return jumlah yang tersimpan."""
        data = [
            (t.tweet_id, t.text, t.created_at.isoformat(), t.user_location)
            for t in tweets
        ]
        self.__conn.executemany(
            "INSERT OR REPLACE INTO tweets VALUES (?, ?, ?, ?)", data
        )
        self.__conn.commit()
        return len(tweets)

    def find_by_id(self, tweet_id: str) -> Optional[Tweet]:
        """Cari satu tweet berdasarkan ID. Return None jika tidak ada."""
        row = self.__conn.execute(
            "SELECT * FROM tweets WHERE tweet_id = ?", (tweet_id,)
        ).fetchone()
        return self.__row_to_tweet(row) if row else None

    def find_all(self) -> List[Tweet]:
        """Ambil semua tweet dari database."""
        rows = self.__conn.execute("SELECT * FROM tweets").fetchall()
        return [self.__row_to_tweet(r) for r in rows]

    def delete(self, tweet_id: str) -> bool:
        """Hapus tweet berdasarkan ID. Return True jika berhasil."""
        cursor = self.__conn.execute(
            "DELETE FROM tweets WHERE tweet_id = ?", (tweet_id,)
        )
        self.__conn.commit()
        return cursor.rowcount > 0

    def count(self) -> int:
        """Hitung jumlah tweet tersimpan."""
        return self.__conn.execute("SELECT COUNT(*) FROM tweets").fetchone()[0]

    def close(self) -> None:
        """Tutup koneksi database."""
        self.__conn.close()

    # ── Private helper ───────────────────────────────────────────────────────

    def __row_to_tweet(self, row: tuple) -> Tweet:
        """Konversi baris database ke objek Tweet."""
        tweet_id, text, created_at_str, user_location = row
        try:
            created_at = datetime.fromisoformat(created_at_str)
        except (ValueError, TypeError):
            created_at = datetime.now()
        return Tweet(
            tweet_id=tweet_id,
            text=text,
            created_at=created_at,
            user_location=user_location or ""
        )

    def __repr__(self) -> str:
        return f"TweetRepository(db={self.__db_path!r}, count={self.count()})"
