"""
services/sentiment_service.py
==============================
Service layer yang mengkoordinasikan analyzer dan repository.

Konsep OOP:
    - Encapsulation : SentimentService menyembunyikan detail koordinasi
    - Dependency Injection: analyzer dan repo di-inject via constructor (SOLID)
"""

from typing import List
from models.tweet import Tweet
from models.sentiment_result import SentimentResult
from models.analysis_report import AnalysisReport
from services.analyzer import BaseAnalyzer
from repositories.tweet_repository import TweetRepository


class SentimentService:
    """
    Service layer untuk analisis sentimen batch.

    Prinsip SOLID yang diterapkan:
        - Single Responsibility: hanya mengurus koordinasi analisis
        - Dependency Inversion : bergantung pada abstraksi (BaseAnalyzer),
                                  bukan implementasi konkret
    """

    def __init__(self, analyzer: BaseAnalyzer, repository: TweetRepository):
        self._analyzer = analyzer          # Dependency Injection
        self._repository = repository

    def analyze_single(self, tweet: Tweet) -> SentimentResult:
        """Analisis satu tweet dan simpan hasilnya."""
        self._repository.save(tweet)
        return self._analyzer.analyze(tweet)

    def analyze_batch(self, tweets: List[Tweet]) -> List[SentimentResult]:
        """
        Analisis banyak tweet sekaligus.
        Mengembalikan list SentimentResult.
        """
        results = []
        for tweet in tweets:
            try:
                result = self.analyze_single(tweet)
                results.append(result)
            except ValueError as e:
                print(f"[SKIP] Tweet {tweet.tweet_id}: {e}")
        return results

    def generate_report(self, tweets: List[Tweet], keyword: str) -> AnalysisReport:
        """Buat laporan analisis lengkap untuk sebuah keyword."""
        report = AnalysisReport(keyword=keyword)
        results = self.analyze_batch(tweets)
        for r in results:
            report.add_result(r)
        return report

    def get_summary(self, keyword: str) -> dict:
        """Ambil summary dari semua tweet yang sudah tersimpan."""
        tweets = self._repository.find_all()
        if not tweets:
            return {"error": "Tidak ada data tersimpan"}
        results = self.analyze_batch(tweets)
        report = AnalysisReport(keyword=keyword, results=results)
        return report.summary()
