"""Unit tests for credibility scoring module."""
import pytest
from utils.credibility import CredibilityScorer


@pytest.fixture
def scorer():
    return CredibilityScorer()


class TestCredibilityScorer:
    def test_known_source_score(self, scorer):
        score = scorer.get_base_score('Reuters')
        assert score == 0.95
    
    def test_known_source_case_insensitive(self, scorer):
        assert scorer.get_base_score('BBC NEWS') == 0.92
        assert scorer.get_base_score('bbc news') == 0.92
    
    def test_unknown_source_default(self, scorer):
        score = scorer.get_base_score('RandomBlog')
        assert score == 0.50
    
    def test_empty_source(self, scorer):
        assert scorer.get_base_score('') == 0.50
        assert scorer.get_base_score(None) == 0.50
    
    def test_historical_update(self, scorer):
        scorer.update_historical_rate('TestSource', 'FAKE')
        scorer.update_historical_rate('TestSource', 'REAL')
        scorer.update_historical_rate('TestSource', 'REAL')
        
        # 1 fake out of 3 = 33% fake rate → historical score ≈ 0.67
        hist_score = scorer.get_historical_score('TestSource')
        assert 0.5 < hist_score < 0.8
    
    def test_combined_score_range(self, scorer):
        score = scorer.get_score('Reuters')
        assert 0.0 <= score <= 1.0
    
    def test_score_all_sources(self, scorer):
        articles = [
            {'source': 'Reuters', 'prediction': 'REAL'},
            {'source': 'Reuters', 'prediction': 'REAL'},
            {'source': 'BBC News', 'prediction': 'FAKE'},
        ]
        scores = scorer.score_all_sources(articles)
        assert 'Reuters' in scores
        assert 'BBC News' in scores
        assert all(0.0 <= s <= 1.0 for s in scores.values())
    
    def test_credibility_labels(self, scorer):
        assert scorer.get_credibility_label(0.90) == 'Highly Credible'
        assert scorer.get_credibility_label(0.75) == 'Credible'
        assert scorer.get_credibility_label(0.55) == 'Moderate'
        assert scorer.get_credibility_label(0.35) == 'Low Credibility'
        assert scorer.get_credibility_label(0.10) == 'Unreliable'
