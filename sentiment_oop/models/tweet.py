"""
models/tweet.py
===============
Model data Tweet — menerapkan konsep ENCAPSULATION.
Atribut disimpan dalam dataclass, akses teks melalui method.
"""

import re
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import List


@dataclass
class Tweet:
    """
    Representasi satu tweet dari Twitter/X API.

    Konsep OOP:
        - Encapsulation : atribut dikelola melalui class, bukan variabel bebas
        - Abstraction   : detail parsing/cleaning tersembunyi di dalam method
    """

    tweet_id: str
    text: str
    created_at: datetime
    user_location: str = ""
    keywords: List[str] = field(default_factory=list)

    # ── Metode publik ────────────────────────────────────────────────────────

    def clean_text(self) -> str:
        """
        Bersihkan teks tweet:
          - Hapus URL
          - Hapus mention (@user)
          - Hapus hashtag (#tag)
          - Ubah ke lowercase
        """
        txt = re.sub(r"http\S+|www\.\S+", "", self.text)   # hapus URL
        txt = re.sub(r"@\w+", "", txt)                       # hapus mention
        txt = re.sub(r"#\w+", "", txt)                       # hapus hashtag
        txt = re.sub(r"\s+", " ", txt)                       # normalise spasi
        return txt.lower().strip()

    def is_indonesian(self) -> bool:
        """Cek apakah lokasi pengguna ada di Indonesia (heuristik sederhana)."""
        return "indonesia" in self.user_location.lower() or "id" in self.user_location.lower()

    def to_dict(self) -> dict:
        """Konversi ke dictionary (untuk serialisasi JSON/CSV)."""
        d = asdict(self)
        d["created_at"] = self.created_at.isoformat()
        return d

    def __repr__(self) -> str:
        preview = self.text[:60] + "..." if len(self.text) > 60 else self.text
        return f"Tweet(id={self.tweet_id!r}, text={preview!r})"
