"""
Duplicate Detection Module for Fake News Detection.
Uses TF-IDF cosine similarity to find duplicate/similar articles across sources.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


class DuplicateDetector:
    """
    Detects duplicate or highly similar news articles across multiple sources.
    
    Usage:
        detector = DuplicateDetector(threshold=0.7)
        groups = detector.find_duplicates(articles_list)
    """

    def __init__(self, threshold: float = 0.65):
        """
        Args:
            threshold: Cosine similarity threshold (0-1). 
                       Articles above this score are considered duplicates.
        """
        self.threshold = threshold
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2)
        )

    def compute_similarity_matrix(self, texts: list) -> np.ndarray:
        """
        Compute pairwise cosine similarity matrix for a list of texts.
        
        Args:
            texts: List of article texts/titles
            
        Returns:
            Similarity matrix (n x n numpy array)
        """
        if not texts or len(texts) < 2:
            return np.array([])

        # Replace None/empty with placeholder
        clean_texts = [t if t and t.strip() else "empty" for t in texts]
        tfidf_matrix = self.vectorizer.fit_transform(clean_texts)
        return cosine_similarity(tfidf_matrix)

    def find_duplicates(self, articles: list) -> list:
        """
        Find groups of duplicate/similar articles.
        
        Args:
            articles: List of dicts with at least 'title' and 'text' keys
            
        Returns:
            List of duplicate groups, each group is a list of article indices
        """
        if not articles or len(articles) < 2:
            return []

        # Combine title + text for better matching
        combined_texts = []
        for article in articles:
            title = article.get('title', '') or ''
            text = article.get('text', '') or ''
            combined = f"{title} {text[:500]}"  # Use first 500 chars of text
            combined_texts.append(combined)

        sim_matrix = self.compute_similarity_matrix(combined_texts)
        if sim_matrix.size == 0:
            return []

        n = len(articles)
        visited = set()
        groups = []

        for i in range(n):
            if i in visited:
                continue
            group = [i]
            for j in range(i + 1, n):
                if j not in visited and sim_matrix[i][j] >= self.threshold:
                    group.append(j)
                    visited.add(j)
            if len(group) > 1:
                groups.append(group)
                visited.add(i)

        return groups

    def find_similar_articles(self, target_text: str, articles: list, top_n: int = 5) -> list:
        """
        Find articles most similar to a target text.
        
        Args:
            target_text: The text to compare against
            articles: List of article dicts
            top_n: Number of similar articles to return
            
        Returns:
            List of (index, similarity_score) tuples, sorted by similarity
        """
        if not articles or not target_text:
            return []

        texts = [target_text]
        for article in articles:
            title = article.get('title', '') or ''
            text = article.get('text', '') or ''
            texts.append(f"{title} {text[:500]}")

        sim_matrix = self.compute_similarity_matrix(texts)
        if sim_matrix.size == 0:
            return []

        # Get similarities of target (first row) with all others
        similarities = sim_matrix[0][1:]  # Skip self-similarity
        top_indices = np.argsort(similarities)[::-1][:top_n]

        return [(int(idx), round(float(similarities[idx]), 4)) for idx in top_indices
                if similarities[idx] > 0.1]
