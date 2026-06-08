"""
models/analysis_report.py
==========================
Model laporan hasil analisis batch.
"""

from dataclasses import dataclass, field
from typing import List
from .sentiment_result import SentimentResult


@dataclass
class AnalysisReport:
    """
    Kumpulan hasil analisis beserta ringkasan statistik.

    Konsep OOP:
        - Encapsulation : kalkulasi statistik tersembunyi dalam method
        - Abstraction   : pengguna cukup panggil .summary() tanpa tahu detailnya
    """

    keyword: str
    results: List[SentimentResult] = field(default_factory=list)

    def add_result(self, result: SentimentResult) -> None:
        self.results.append(result)

    # ── Statistik ────────────────────────────────────────────────────────────

    def count_by_label(self, label: str) -> int:
        return sum(1 for r in self.results if r.label == label)

    def percentage(self, label: str) -> float:
        if not self.results:
            return 0.0
        return round(self.count_by_label(label) / len(self.results) * 100, 2)

    def average_score(self) -> float:
        if not self.results:
            return 0.0
        return round(sum(r.score for r in self.results) / len(self.results), 4)

    def summary(self) -> dict:
        """Ringkasan statistik seluruh hasil analisis."""
        return {
            "keyword": self.keyword,
            "total": len(self.results),
            "positif": self.count_by_label("Positif"),
            "negatif": self.count_by_label("Negatif"),
            "netral": self.count_by_label("Netral"),
            "pct_positif": self.percentage("Positif"),
            "pct_negatif": self.percentage("Negatif"),
            "pct_netral": self.percentage("Netral"),
            "avg_score": self.average_score(),
        }

    def __repr__(self) -> str:
        s = self.summary()
        return (f"AnalysisReport(keyword={self.keyword!r}, total={s['total']}, "
                f"pos={s['pct_positif']}%, neg={s['pct_negatif']}%)")
