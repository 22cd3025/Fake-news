"""
Sentiment Analysis Module for Fake News Detection.
Uses TextBlob for polarity and subjectivity scoring.
"""

from textblob import TextBlob


class SentimentAnalyzer:
    """
    Analyzes sentiment of news articles using TextBlob.
    
    Usage:
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("This is great news for the economy!")
        # result = {'polarity': 0.8, 'subjectivity': 0.75, 'label': 'positive'}
    """

    @staticmethod
    def analyze(text: str) -> dict:
        """
        Analyze sentiment of given text.
        
        Returns:
            dict with keys:
                - polarity: float [-1.0 (negative) to 1.0 (positive)]
                - subjectivity: float [0.0 (objective) to 1.0 (subjective)]
                - label: str ('positive', 'negative', or 'neutral')
        """
        if not text or not text.strip():
            return {
                'polarity': 0.0,
                'subjectivity': 0.0,
                'label': 'neutral'
            }

        blob = TextBlob(text)
        polarity = round(blob.sentiment.polarity, 4)
        subjectivity = round(blob.sentiment.subjectivity, 4)

        if polarity > 0.1:
            label = 'positive'
        elif polarity < -0.1:
            label = 'negative'
        else:
            label = 'neutral'

        return {
            'polarity': polarity,
            'subjectivity': subjectivity,
            'label': label
        }

    @staticmethod
    def batch_analyze(texts: list) -> list:
        """Analyze sentiment for a batch of texts."""
        analyzer = SentimentAnalyzer()
        return [analyzer.analyze(text) for text in texts]

    @staticmethod
    def get_subjectivity_label(subjectivity: float) -> str:
        """Classify subjectivity score into a human-readable label."""
        if subjectivity < 0.3:
            return 'objective'
        elif subjectivity < 0.6:
            return 'moderate'
        else:
            return 'subjective'
