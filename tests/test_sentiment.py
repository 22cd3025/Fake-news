"""Unit tests for sentiment analysis module."""
import pytest
from utils.sentiment import SentimentAnalyzer


class TestSentimentAnalyzer:
    def test_positive_sentiment(self):
        result = SentimentAnalyzer.analyze("This is wonderful and amazing news!")
        assert result['label'] == 'positive'
        assert result['polarity'] > 0
    
    def test_negative_sentiment(self):
        result = SentimentAnalyzer.analyze("This is terrible and horrible news.")
        assert result['label'] == 'negative'
        assert result['polarity'] < 0
    
    def test_neutral_sentiment(self):
        result = SentimentAnalyzer.analyze("The event took place on Monday.")
        assert result['label'] == 'neutral'
        assert -0.1 <= result['polarity'] <= 0.1
    
    def test_empty_text(self):
        result = SentimentAnalyzer.analyze("")
        assert result['polarity'] == 0.0
        assert result['subjectivity'] == 0.0
        assert result['label'] == 'neutral'
    
    def test_none_text(self):
        result = SentimentAnalyzer.analyze(None)
        assert result['label'] == 'neutral'
    
    def test_result_structure(self):
        result = SentimentAnalyzer.analyze("Test text.")
        assert 'polarity' in result
        assert 'subjectivity' in result
        assert 'label' in result
        assert isinstance(result['polarity'], float)
        assert isinstance(result['subjectivity'], float)
        assert result['label'] in ('positive', 'negative', 'neutral')
    
    def test_polarity_range(self):
        result = SentimentAnalyzer.analyze("Amazing fantastic beautiful wonderful!")
        assert -1.0 <= result['polarity'] <= 1.0
    
    def test_subjectivity_range(self):
        result = SentimentAnalyzer.analyze("I think this is great!")
        assert 0.0 <= result['subjectivity'] <= 1.0
    
    def test_batch_analyze(self):
        texts = ["Great news!", "Bad news.", "Just news."]
        results = SentimentAnalyzer.batch_analyze(texts)
        assert len(results) == 3
        assert isinstance(results[0], dict)
    
    def test_subjectivity_label(self):
        assert SentimentAnalyzer.get_subjectivity_label(0.1) == 'objective'
        assert SentimentAnalyzer.get_subjectivity_label(0.4) == 'moderate'
        assert SentimentAnalyzer.get_subjectivity_label(0.8) == 'subjective'
