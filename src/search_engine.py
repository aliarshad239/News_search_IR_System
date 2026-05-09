from typing import List, Optional
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from preprocess import preprocess_text


class NewsIRSystem:
    def __init__(self, dataframe: pd.DataFrame):
        self.dataframe = dataframe.reset_index(drop=True)
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.tfidf_matrix = self.vectorizer.fit_transform(self.dataframe["processed_text"])

    def search(
        self,
        query: str,
        top_k: int = 5,
        category: Optional[str] = None,
        min_score: float = 0.0,
    ) -> List[dict]:
        processed_query = preprocess_text(query)

        if not processed_query.strip():
            return []

        query_vector = self.vectorizer.transform([processed_query])
        similarity_scores = cosine_similarity(query_vector, self.tfidf_matrix).flatten()

        candidate_indices = list(range(len(self.dataframe)))

        if category and category != "All":
            candidate_indices = [
                i for i in candidate_indices
                if str(self.dataframe.iloc[i]["category"]).strip().lower() == category.strip().lower()
            ]

        scored_results = []
        for i in candidate_indices:
            score = float(similarity_scores[i])
            if score > min_score:
                scored_results.append(
                    {
                        "title": self.dataframe.iloc[i]["title"],
                        "content": self.dataframe.iloc[i]["content"],
                        "category": self.dataframe.iloc[i]["category"],
                        "score": score,
                        "source": "Local Dataset",
                    }
                )

        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results[:top_k]