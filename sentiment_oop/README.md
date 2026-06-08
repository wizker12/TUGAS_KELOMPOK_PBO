# Analisis Sentimen Media Sosial terhadap Tren AI di Indonesia
## Implementasi Object-Oriented Programming (PBO 2026)

### Struktur Proyek
```
sentiment_oop/
├── models/
│   ├── tweet.py              # Encapsulation
│   ├── sentiment_result.py   # Encapsulation + Validation
│   └── analysis_report.py    # Abstraction
├── services/
│   ├── analyzer.py           # Abstraction + Inheritance + Polymorphism
│   └── sentiment_service.py  # Dependency Injection (SOLID)
├── repositories/
│   └── tweet_repository.py   # Repository Pattern + Encapsulation
├── tests/
│   └── test_models.py        # 18 Unit Tests
├── main.py                   # Entry Point
├── requirements.txt
└── README.md
```

### Instalasi & Jalankan
```bash
pip install -r requirements.txt
python main.py --keyword "ChatGPT" --limit 20 --analyzer vader
python main.py --keyword "Gemini"  --limit 20 --analyzer textblob
```

### Jalankan Unit Tests
```bash
python -m pytest tests/ -v
```

### Konsep OOP yang Diimplementasikan
| Konsep | Lokasi | Deskripsi |
|--------|--------|-----------|
| Encapsulation | Tweet, SentimentResult, TweetRepository | Atribut private, akses via method |
| Inheritance | VADERAnalyzer, TextBlobAnalyzer, IndoBERTAnalyzer | Mewarisi BaseAnalyzer |
| Polymorphism | analyze() di setiap Analyzer | Interface sama, implementasi beda |
| Abstraction | BaseAnalyzer (ABC) | Sembunyikan detail dari client |
