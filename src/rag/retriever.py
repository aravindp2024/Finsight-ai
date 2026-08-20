from __future__ import annotations

from dataclasses import dataclass
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.config import DOCS_DIR


@dataclass
class RetrievedDocument:
    document_id: str
    title: str
    content: str
    score: float


class LocalRetriever:
    def __init__(self) -> None:
        source = DOCS_DIR / "financial_commentary.csv"
        if not source.exists():
            from src.data.generate_data import generate
            generate()
        self.docs = pd.read_csv(source)
        corpus = (self.docs["title"].fillna("") + " " + self.docs["content"].fillna("")).tolist()
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 3) -> list[RetrievedDocument]:
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix)[0]
        ranked = scores.argsort()[::-1][:top_k]
        return [
            RetrievedDocument(
                document_id=str(self.docs.iloc[i]["document_id"]),
                title=str(self.docs.iloc[i]["title"]),
                content=str(self.docs.iloc[i]["content"]),
                score=float(scores[i]),
            )
            for i in ranked if scores[i] > 0
        ]
