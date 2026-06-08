"""
services/analyzer.py
=====================
Abstract base class dan implementasi konkret analizer sentimen.

Konsep OOP yang didemonstrasikan:
    - Abstraction   : BaseAnalyzer adalah abstract class
    - Inheritance   : VADERAnalyzer & TextBlobAnalyzer mewarisi BaseAnalyzer
    - Polymorphism  : metode analyze() dipanggil dengan cara yang sama,
                      tapi implementasinya berbeda di setiap subclass
    - Encapsulation : atribut _model_name dilindungi dengan name mangling
"""

from abc import ABC, abstractmethod
import re
from models.tweet import Tweet
from models.sentiment_result import SentimentResult


# ─── ABSTRACT BASE CLASS ────────────────────────────────────────────────────────

class BaseAnalyzer(ABC):
    """
    Kelas abstrak yang mendefinisikan kontrak (interface) untuk semua analyzer.

    Siapapun yang mengimplementasikan BaseAnalyzer WAJIB menyediakan:
        - analyze(tweet) -> SentimentResult
    """

    def __init__(self, model_name: str):
        self.__model_name = model_name  # Encapsulation: private attribute

    @property
    def model_name(self) -> str:
        """Getter untuk model_name (Encapsulation)."""
        return self.__model_name

    @abstractmethod
    def analyze(self, tweet: Tweet) -> SentimentResult:
        """
        Analisis sentimen satu tweet.
        Subclass WAJIB mengimplementasikan metode ini (Abstraction).
        """
        pass  # Tidak bisa dipanggil langsung

    def preprocess(self, text: str) -> str:
        """
        Preprocessing dasar yang diwarisi semua subclass (Inheritance).
        Subclass bisa override jika perlu preprocessing khusus.
        """
        text = text.lower().strip()
        text = re.sub(r"\s+", " ", text)
        return text

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(model={self.__model_name!r})"


# ─── CONCRETE CLASS 1: VADER ────────────────────────────────────────────────────

class VADERAnalyzer(BaseAnalyzer):
    """
    Analizer berbasis VADER (Valence Aware Dictionary and sEntiment Reasoner).
    Cocok untuk teks informal, termasuk tweet.

    Inheritance : mewarisi BaseAnalyzer
    Polymorphism: override metode analyze()
    """

    def __init__(self):
        super().__init__("VADER")
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            self._sia = SentimentIntensityAnalyzer()
        except ImportError:
            # Fallback sederhana jika library belum terinstall
            self._sia = None

    def analyze(self, tweet: Tweet) -> SentimentResult:
        """Implementasi analyze() dengan VADER (Polymorphism)."""
        if tweet.text.strip() == "":
            raise ValueError("Teks tweet tidak boleh kosong!")

        text = self.preprocess(tweet.clean_text())

        if self._sia:
            scores = self._sia.polarity_scores(text)
            compound = scores["compound"]
        else:
            # Fallback naive: hitung kata positif/negatif
            compound = self._naive_score(text)

        if compound >= 0.05:
            label = "Positif"
        elif compound <= -0.05:
            label = "Negatif"
        else:
            label = "Netral"

        return SentimentResult(
            tweet_id=tweet.tweet_id,
            label=label,
            score=compound,
            confidence=abs(compound)
        )

    def _naive_score(self, text: str) -> float:
        """Fallback: hitung sentimen berdasarkan kamus kata sederhana."""
        pos_words = {"bagus", "keren", "mantap", "hebat", "suka", "senang",
                     "luar biasa", "terbaik", "good", "great", "amazing", "love"}
        neg_words = {"jelek", "buruk", "ancaman", "takut", "rugi", "susah",
                     "payah", "bad", "terrible", "hate", "awful", "poor"}
        words = set(text.split())
        pos = len(words & pos_words)
        neg = len(words & neg_words)
        total = pos + neg
        if total == 0:
            return 0.0
        return (pos - neg) / total


# ─── CONCRETE CLASS 2: TextBlob ─────────────────────────────────────────────────

class TextBlobAnalyzer(BaseAnalyzer):
    """
    Analizer berbasis TextBlob.
    Lebih baik untuk teks bahasa Inggris.

    Inheritance : mewarisi BaseAnalyzer
    Polymorphism: override metode analyze() dan preprocess()
    """

    def __init__(self):
        super().__init__("TextBlob")

    def preprocess(self, text: str) -> str:
        """
        Override preprocess() — TextBlob butuh teks yang lebih bersih.
        Polymorphism: perilaku preprocess berbeda dari BaseAnalyzer.
        """
        text = super().preprocess(text)          # panggil parent dulu
        text = re.sub(r"[^a-zA-Z\s]", "", text)  # hapus angka & simbol
        return text

    def analyze(self, tweet: Tweet) -> SentimentResult:
        """Implementasi analyze() dengan TextBlob (Polymorphism)."""
        if tweet.text.strip() == "":
            raise ValueError("Teks tweet tidak boleh kosong!")

        text = self.preprocess(tweet.clean_text())

        try:
            from textblob import TextBlob
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity  # -1.0 s/d 1.0
        except ImportError:
            polarity = 0.0

        if polarity > 0.1:
            label = "Positif"
        elif polarity < -0.1:
            label = "Negatif"
        else:
            label = "Netral"

        return SentimentResult(
            tweet_id=tweet.tweet_id,
            label=label,
            score=polarity,
            confidence=abs(polarity)
        )


# ─── CONCRETE CLASS 3: IndoBERT (Placeholder) ───────────────────────────────────

class IndoBERTAnalyzer(BaseAnalyzer):
    """
    Analizer berbasis model IndoBERT (model transformer untuk Bahasa Indonesia).
    Akurasi tertinggi untuk tweet berbahasa Indonesia + slang.

    Catatan: memerlukan transformers + model pretrained dari HuggingFace.
             Implementasi ini adalah placeholder demonstratif.

    Inheritance : mewarisi BaseAnalyzer
    Polymorphism: override analyze()
    """

    def __init__(self):
        super().__init__("IndoBERT")
        self._model = None
        self._tokenizer = None
        self._load_model()

    def _load_model(self):
        """Load model IndoBERT dari HuggingFace (jika tersedia)."""
        try:
            from transformers import pipeline
            self._model = pipeline(
                "text-classification",
                model="w11wo/indonesian-roberta-base-sentiment-classifier"
            )
        except (ImportError, Exception):
            # Model belum terinstall — gunakan fallback VADER
            pass

    def analyze(self, tweet: Tweet) -> SentimentResult:
        """Implementasi analyze() dengan IndoBERT (Polymorphism)."""
        if tweet.text.strip() == "":
            raise ValueError("Teks tweet tidak boleh kosong!")

        text = self.preprocess(tweet.clean_text())

        if self._model:
            result = self._model(text[:512])[0]  # BERT max 512 token
            raw_label = result["label"].lower()
            score = result["score"]

            if "pos" in raw_label:
                label, sentiment_score = "Positif", score
            elif "neg" in raw_label:
                label, sentiment_score = "Negatif", -score
            else:
                label, sentiment_score = "Netral", 0.0
        else:
            # Fallback ke VADER jika IndoBERT tidak tersedia
            fallback = VADERAnalyzer()
            return fallback.analyze(tweet)

        return SentimentResult(
            tweet_id=tweet.tweet_id,
            label=label,
            score=sentiment_score,
            confidence=score
        )
