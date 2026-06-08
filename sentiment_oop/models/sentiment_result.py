"""
models/sentiment_result.py
===========================
Model hasil analisis sentimen.

Konsep OOP:
    - Encapsulation : data label & score dikemas rapi, tidak bisa dimodifikasi
                      sembarangan dari luar (pakai property)
"""

from dataclasses import dataclass


@dataclass
class SentimentResult:
    """
    Hasil analisis sentimen untuk satu tweet.

    Atribut:
        tweet_id    : ID tweet yang dianalisis
        label       : 'Positif' | 'Negatif' | 'Netral'
        score       : float antara -1.0 (sangat negatif) s/d 1.0 (sangat positif)
        confidence  : tingkat kepercayaan model (0.0 – 1.0)
    """

    tweet_id: str
    label: str
    score: float
    confidence: float = 0.0

    def __post_init__(self):
        valid_labels = {"Positif", "Negatif", "Netral"}
        if self.label not in valid_labels:
            raise ValueError(f"Label tidak valid: {self.label!r}. Pilih dari {valid_labels}")
        if not -1.0 <= self.score <= 1.0:
            raise ValueError(f"Score harus antara -1.0 dan 1.0, bukan {self.score}")

    # ── Metode helper (query) ────────────────────────────────────────────────

    def is_positive(self) -> bool:
        return self.label == "Positif"

    def is_negative(self) -> bool:
        return self.label == "Negatif"

    def is_neutral(self) -> bool:
        return self.label == "Netral"

    def to_dict(self) -> dict:
        return {
            "tweet_id": self.tweet_id,
            "label": self.label,
            "score": round(self.score, 4),
            "confidence": round(self.confidence, 4),
        }

    def __repr__(self) -> str:
        return (f"SentimentResult(id={self.tweet_id!r}, "
                f"label={self.label!r}, score={self.score:.3f})")
