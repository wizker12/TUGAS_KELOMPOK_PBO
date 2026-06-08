"""
tests/test_models.py
=====================
Unit tests untuk semua model (Tweet, SentimentResult, AnalysisReport).
Jalankan: python -m pytest tests/ -v
"""

import unittest
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.tweet import Tweet
from models.sentiment_result import SentimentResult
from models.analysis_report import AnalysisReport
from services.analyzer import VADERAnalyzer
from repositories.tweet_repository import TweetRepository


class TestTweetModel(unittest.TestCase):

    def setUp(self):
        self.tweet = Tweet(
            tweet_id="001",
            text="ChatGPT keren banget! https://openai.com @elonmusk #AI",
            created_at=datetime(2024, 6, 1, 10, 0),
            user_location="Jakarta, Indonesia"
        )

    def test_clean_text_removes_url(self):
        self.assertNotIn("https://", self.tweet.clean_text())

    def test_clean_text_removes_mention(self):
        self.assertNotIn("@elonmusk", self.tweet.clean_text())

    def test_clean_text_is_lowercase(self):
        cleaned = self.tweet.clean_text()
        self.assertEqual(cleaned, cleaned.lower())

    def test_is_indonesian_true(self):
        self.assertTrue(self.tweet.is_indonesian())

    def test_to_dict_has_required_keys(self):
        d = self.tweet.to_dict()
        for key in ["tweet_id", "text", "created_at"]:
            self.assertIn(key, d)


class TestSentimentResult(unittest.TestCase):

    def test_valid_positive(self):
        r = SentimentResult("001", "Positif", 0.8)
        self.assertTrue(r.is_positive())

    def test_invalid_label_raises(self):
        with self.assertRaises(ValueError):
            SentimentResult("003", "Tidak_Valid", 0.5)

    def test_score_out_of_range_raises(self):
        with self.assertRaises(ValueError):
            SentimentResult("004", "Positif", 1.5)


class TestAnalysisReport(unittest.TestCase):

    def setUp(self):
        self.report = AnalysisReport(keyword="ChatGPT")
        self.report.add_result(SentimentResult("1", "Positif", 0.8))
        self.report.add_result(SentimentResult("2", "Positif", 0.6))
        self.report.add_result(SentimentResult("3", "Negatif", -0.5))
        self.report.add_result(SentimentResult("4", "Netral", 0.02))

    def test_count_positif(self):
        self.assertEqual(self.report.count_by_label("Positif"), 2)

    def test_percentage_positif(self):
        self.assertAlmostEqual(self.report.percentage("Positif"), 50.0)

    def test_summary_keys(self):
        s = self.report.summary()
        for key in ["total", "positif", "negatif", "netral"]:
            self.assertIn(key, s)


class TestVADERAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = VADERAnalyzer()

    def _tweet(self, text):
        return Tweet(tweet_id="t1", text=text, created_at=datetime.now())

    def test_returns_valid_label(self):
        result = self.analyzer.analyze(self._tweet("AI itu ancaman pekerjaan!"))
        self.assertIn(result.label, {"Positif", "Negatif", "Netral"})

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            self.analyzer.analyze(self._tweet(""))

    def test_score_in_range(self):
        result = self.analyzer.analyze(self._tweet("Saya suka AI"))
        self.assertGreaterEqual(result.score, -1.0)
        self.assertLessEqual(result.score, 1.0)


class TestTweetRepository(unittest.TestCase):

    def setUp(self):
        self.repo = TweetRepository(db_path=":memory:")
        self.tweet = Tweet("r001", "Test tweet", datetime.now(), "Samarinda, ID")

    def test_save_and_find(self):
        self.repo.save(self.tweet)
        found = self.repo.find_by_id("r001")
        self.assertIsNotNone(found)
        self.assertEqual(found.tweet_id, "r001")

    def test_find_nonexistent_returns_none(self):
        self.assertIsNone(self.repo.find_by_id("tidak_ada"))

    def test_count(self):
        self.assertEqual(self.repo.count(), 0)
        self.repo.save(self.tweet)
        self.assertEqual(self.repo.count(), 1)

    def test_delete(self):
        self.repo.save(self.tweet)
        self.assertTrue(self.repo.delete("r001"))

    def tearDown(self):
        self.repo.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
