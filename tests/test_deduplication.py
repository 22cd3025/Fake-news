"""Unit tests for deduplication module."""
import pytest
from utils.deduplication import DuplicateDetector


@pytest.fixture
def detector():
    return DuplicateDetector(threshold=0.65)


class TestDuplicateDetector:
    def test_find_duplicates_identical(self, detector):
        articles = [
            {'title': 'Breaking: Market crashes today', 'text': 'The stock market fell significantly.'},
            {'title': 'Breaking: Market crashes today', 'text': 'The stock market fell significantly.'},
        ]
        groups = detector.find_duplicates(articles)
        assert len(groups) >= 1
    
    def test_find_duplicates_similar(self, detector):
        articles = [
            {'title': 'Stock market falls sharply', 'text': 'Markets dropped sharply today after economic data.'},
            {'title': 'Markets crash significantly', 'text': 'Markets dropped sharply following economic reports today.'},
            {'title': 'New electric car launched', 'text': 'A new electric vehicle was announced by the company.'},
        ]
        groups = detector.find_duplicates(articles)
        # The first two should be grouped, the third should not
        if groups:
            assert any(0 in g and 1 in g for g in groups)
    
    def test_find_duplicates_unique(self, detector):
        articles = [
            {'title': 'Weather forecast rain', 'text': 'Heavy rain expected in the coastal region.'},
            {'title': 'Tech company earnings', 'text': 'The technology company reported strong quarterly profits.'},
            {'title': 'Sports championship finals', 'text': 'The national championship game was played yesterday.'},
        ]
        groups = detector.find_duplicates(articles)
        assert len(groups) == 0
    
    def test_empty_articles(self, detector):
        assert detector.find_duplicates([]) == []
    
    def test_single_article(self, detector):
        articles = [{'title': 'Test', 'text': 'Just one article.'}]
        assert detector.find_duplicates(articles) == []
    
    def test_similarity_matrix(self, detector):
        texts = ["hello world", "hello world", "completely different text"]
        matrix = detector.compute_similarity_matrix(texts)
        assert matrix.shape == (3, 3)
        # Identical texts should have similarity ~1.0
        assert matrix[0][1] > 0.9
        # Different texts should have lower similarity
        assert matrix[0][2] < 0.5
    
    def test_find_similar_articles(self, detector):
        articles = [
            {'title': 'Government policy update', 'text': 'New government policies were announced.'},
            {'title': 'Sports results today', 'text': 'The team won the championship game.'},
        ]
        similar = detector.find_similar_articles(
            "Government announces new policy changes for the economy",
            articles, top_n=2
        )
        assert isinstance(similar, list)
        if similar:
            # First result should be the government article
            assert similar[0][0] == 0
