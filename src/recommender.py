import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .utils import TextPreprocessor
from .logger import log

class NewsRecommender:
    """
    Core engine for calculating similarity between user queries and news articles.
    """
    def __init__(self, csv_path):
        log.info(f"Initializing NewsRecommender with data from {csv_path}")
        self.preprocessor = TextPreprocessor()
        self.df = pd.read_csv(csv_path)
        self.vectorizer = TfidfVectorizer(max_features=5000, stop_words="english")
        self._prepare_data()

    def _prepare_data(self):
        log.info("Preparing internal news dataset...")
        # Standardize the content field
        cols = ["title", "summary", "keywords", "title_summary"]
        for col in cols:
            self.df[col] = self.df[col].fillna("").astype(str)

        self.df["combined_content"] = self.df[cols].agg(' '.join, axis=1)
        self.df["processed_content"] = self.df["combined_content"].apply(
            lambda x: self.preprocessor.clean(x, use_stemming=True)
        )

        # Fit TF-IDF model
        self.tfidf_matrix = self.vectorizer.fit_transform(self.df["processed_content"])
        log.info(f"Dataset prepared. TF-IDF matrix shape: {self.tfidf_matrix.shape}")

    def extract_keywords(self, text: str) -> str:
        """
        Returns cleaned tokens suitable for API searches (no stemming).
        """
        keywords = self.preprocessor.clean(text, use_stemming=False)
        log.info(f"Extracted keywords for API query: {keywords}")
        return keywords

    def get_recommendations(self, user_text, num_articles=5):
        """
        Finds top N matching articles from the local dataset.
        """
        log.info(f"Getting local recommendations for text: {user_text[:50]}...")
        processed_user_text = self.preprocessor.clean(user_text, use_stemming=True)
        user_vector = self.vectorizer.transform([processed_user_text])

        similarities = cosine_similarity(user_vector, self.tfidf_matrix).flatten()
        related_docs_indices = similarities.argsort()[-num_articles:][::-1]

        recommendations = []
        for idx in related_docs_indices:
            score = similarities[idx]
            if score > 0:
                recommendations.append({
                    "title": self.df.iloc[idx]["title"],
                    "summary": self.df.iloc[idx]["summary"],
                    "link": self.df.iloc[idx]["link"],
                    "score": round(float(score) * 100, 2)
                })

        log.info(f"Found {len(recommendations)} local recommendations.")
        return recommendations

    def rank_external_articles(self, user_text, external_articles, num_articles=5):
        """
        Ranks external articles provided by an API using the internal TF-IDF model.
        """
        if not external_articles:
            log.warning("No external articles provided to rank.")
            return []

        log.info(f"Ranking {len(external_articles)} external articles...")
        processed_user_text = self.preprocess_text_internal(user_text)
        user_vector = self.vectorizer.transform([processed_user_text])

        external_contents = []
        for art in external_articles:
            combined = f"{art['title']} {art['summary']}"
            external_contents.append(self.preprocessor.clean(combined, use_stemming=True))

        external_matrix = self.vectorizer.transform(external_contents)
        similarities = cosine_similarity(user_vector, external_matrix).flatten()
        related_indices = similarities.argsort()[-num_articles:][::-1]

        recommendations = []
        for idx in related_indices:
            score = similarities[idx]
            if score > 0:
                art = external_articles[idx]
                recommendations.append({
                    "title": art["title"],
                    "summary": art["summary"],
                    "link": art["link"],
                    "score": round(float(score) * 100, 2)
                })

        log.info(f"Ranked and selected {len(recommendations)} external articles.")
        return recommendations

    def preprocess_text_internal(self, text):
        # Helper to maintain compatibility with the current logic
        return self.preprocessor.clean(text, use_stemming=True)
