"""
main.py
========
Entry point aplikasi analisis sentimen AI di media sosial.

Jalankan:
    python main.py --keyword "ChatGPT" --limit 10 --analyzer vader

Requirements:
    pip install vaderSentiment textblob
"""

import argparse
import json
from datetime import datetime, timedelta
import random

from models.tweet import Tweet
from models.analysis_report import AnalysisReport
from services.analyzer import VADERAnalyzer, TextBlobAnalyzer, IndoBERTAnalyzer
from services.sentiment_service import SentimentService
from repositories.tweet_repository import TweetRepository




SAMPLE_TWEETS = [
    "ChatGPT keren banget! Bisa bantu saya bikin laporan dalam 5 menit!",
    "Khawatir banget sama AI, nanti kerjaan gue bisa diambil alih sama robot",
    "Hari ini pertama kali nyoba Gemini, lumayan sih buat bantu coding",
    "AI tuh ancaman nyata buat banyak profesi. Harus waspada!",
    "Dengan ChatGPT, produktivitas gue naik 3x lipat! Ini masa depannya",
    "Takut AI bakal gantiin semua pekerjaan manusia dalam 10 tahun ke depan",
    "Cobain Copilot buat ngoding, hasilnya oke tapi masih perlu dicek manual",
    "AI generatif emang canggih, tapi belum bisa gantiin kreativitas manusia",
    "Indosat udah pakai AI buat customer service, menurutku bagus banget!",
    "Belum terlalu paham ChatGPT, cuma tau ini AI buatan OpenAI",
    "DeepSeek dari China mantap juga ternyata, gratis lagi!",
    "AI Art bikin seniman khawatir, karya mereka bisa ditiru sembarangan",
    "Pakai Gemini buat translate dokumen, akurat banget untuk Bahasa Indonesia",
    "Takut AI bakal disalahgunakan untuk hoaks dan deepfake",
    "Pemerintah harus segera buat regulasi AI yang jelas dan tegas!",
    "ChatGPT bantu gue lulus skripsi lebih cepat, terima kasih OpenAI!",
    "AI bukan musuh manusia, tapi alat yang bisa dipakai dengan bijak",
    "Dosen bilang dilarang pakai ChatGPT, tapi susah banget buat tidak pakai",
    "Gemini lumayan buat cari referensi jurnal, lebih cepat dari Google",
    "Takjub sama kemampuan AI sekarang, 10 tahun lagi bakal lebih canggih lagi",
]


def build_sample_tweets(keyword: str, limit: int) -> list:
    """Buat sample tweet untuk demo (tanpa API key sesungguhnya)."""
    tweets = []
    base_time = datetime.now() - timedelta(days=30)
    locations = ["Jakarta, Indonesia", "Surabaya, Indonesia", "Bandung, ID",
                 "Medan, Indonesia", "Yogyakarta, ID", "Makassar, Indonesia"]

    for i in range(min(limit, len(SAMPLE_TWEETS))):
        tweet = Tweet(
            tweet_id=f"demo_{i+1:04d}",
            text=SAMPLE_TWEETS[i],
            created_at=base_time + timedelta(days=random.randint(0, 29),
                                              hours=random.randint(0, 23)),
            user_location=random.choice(locations),
            keywords=[keyword]
        )
        tweets.append(tweet)

    return tweets


def get_analyzer(name: str):
    """Factory function untuk memilih analyzer (Strategy Pattern)."""
    analyzers = {
        "vader": VADERAnalyzer,
        "textblob": TextBlobAnalyzer,
        "indobert": IndoBERTAnalyzer,
    }
    if name.lower() not in analyzers:
        print(f"[WARNING] Analyzer '{name}' tidak dikenal. Menggunakan VADER.")
        name = "vader"
    return analyzers[name.lower()]()


def print_report(report: AnalysisReport):
    """Tampilkan laporan di terminal."""
    s = report.summary()
    print("\n" + "═" * 45)
    print("        HASIL ANALISIS SENTIMEN AI")
    print("═" * 45)
    print(f"  Keyword   : {s['keyword']}")
    print(f"  Total     : {s['total']} tweet")
    print("─" * 45)
    print(f"  ✅ Positif : {s['positif']:>4} tweet  ({s['pct_positif']:>5.1f}%)")
    print(f"  ❌ Negatif : {s['negatif']:>4} tweet  ({s['pct_negatif']:>5.1f}%)")
    print(f"  ➖ Netral  : {s['netral']:>4} tweet  ({s['pct_netral']:>5.1f}%)")
    print("─" * 45)
    print(f"  Avg Score : {s['avg_score']:>+.4f}")
    print("═" * 45 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Analisis Sentimen AI di Media Sosial (OOP Demo)")
    parser.add_argument("--keyword", default="ChatGPT", help="Keyword yang dianalisis")
    parser.add_argument("--limit", type=int, default=20, help="Jumlah tweet")
    parser.add_argument("--analyzer", default="vader", choices=["vader", "textblob", "indobert"])
    parser.add_argument("--output", default=None, help="Simpan hasil ke file JSON")
    args = parser.parse_args()

    print(f"\n[INFO] Menyiapkan {args.limit} sample tweet untuk keyword: '{args.keyword}'...")
    tweets = build_sample_tweets(args.keyword, args.limit)

    print(f"[INFO] Menggunakan analyzer: {args.analyzer.upper()}")
    analyzer = get_analyzer(args.analyzer)
    repository = TweetRepository(db_path=":memory:")   # in-memory DB untuk demo
    service = SentimentService(analyzer=analyzer, repository=repository)

    print(f"[INFO] Menganalisis {len(tweets)} tweet...")
    report = service.generate_report(tweets, keyword=args.keyword)

    print_report(report)

    # Detail per tweet
    print("DETAIL PER TWEET:")
    print("-" * 70)
    for i, (tweet, result) in enumerate(zip(tweets, report.results)):
        emoji = "✅" if result.is_positive() else "❌" if result.is_negative() else "➖"
        preview = tweet.text[:55] + "..." if len(tweet.text) > 55 else tweet.text
        print(f"  {i+1:2}. {emoji} [{result.label:8s}] {preview}")
    print()

    if args.output:
        data = {
            "summary": report.summary(),
            "results": [r.to_dict() for r in report.results]
        }
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[INFO] Hasil disimpan ke: {args.output}")

    repository.close()


if __name__ == "__main__":
    main()
