"""
Source Credibility Scoring Module for Fake News Detection.
Assigns credibility scores to news sources based on domain reputation
and historical fake news rate.
"""


class CredibilityScorer:
    """
    Scores the credibility of a news source on a scale of 0.0 to 1.0.
    
    Uses a combination of:
    - Pre-defined reputation scores for known domains
    - Historical fake news rate from predictions
    - Content quality signals
    
    Usage:
        scorer = CredibilityScorer()
        score = scorer.get_score('Reuters')
        scores = scorer.score_all_sources(articles_df)
    """

    # Pre-defined reputation tiers based on media credibility research
    # Scale: 0.0 (least credible) to 1.0 (most credible)
    KNOWN_SOURCES = {
        # Tier 1: Major international wire services and established outlets
        'reuters': 0.95,
        'bbc news': 0.92,
        'associated press': 0.94,
        'bbc': 0.92,
        'the guardian': 0.88,

        # Tier 2: Major national outlets
        'cnn': 0.82,
        'the hindu': 0.85,
        'ndtv': 0.83,
        'times of india': 0.80,
        'the new york times': 0.90,
        'washington post': 0.88,

        # Tier 3: Specialized outlets
        'bloomberg': 0.90,
        'moneycontrol': 0.78,
        'techcrunch': 0.82,
        'espn': 0.85,
        'wired': 0.80,

        # Tier 4: Default for unknown sources
    }

    DEFAULT_SCORE = 0.50  # Unknown sources get a neutral score

    def __init__(self):
        self.historical_rates = {}  # source -> {total: int, fake: int}

    def get_base_score(self, source: str) -> float:
        """Get the pre-defined reputation score for a source."""
        if not source:
            return self.DEFAULT_SCORE
        source_lower = source.lower().strip()
        return self.KNOWN_SOURCES.get(source_lower, self.DEFAULT_SCORE)

    def update_historical_rate(self, source: str, prediction: str):
        """Update historical fake/real counts for a source."""
        source_lower = source.lower().strip()
        if source_lower not in self.historical_rates:
            self.historical_rates[source_lower] = {'total': 0, 'fake': 0}

        self.historical_rates[source_lower]['total'] += 1
        if prediction.upper() == 'FAKE':
            self.historical_rates[source_lower]['fake'] += 1

    def get_historical_score(self, source: str) -> float:
        """
        Calculate credibility based on historical fake news rate.
        Returns 1.0 if no history, otherwise (1 - fake_rate).
        """
        source_lower = source.lower().strip()
        if source_lower not in self.historical_rates:
            return 1.0

        data = self.historical_rates[source_lower]
        if data['total'] == 0:
            return 1.0

        fake_rate = data['fake'] / data['total']
        return round(1.0 - fake_rate, 4)

    def get_score(self, source: str) -> float:
        """
        Get the combined credibility score for a source.
        Weighted: 60% base reputation + 40% historical performance.
        """
        base = self.get_base_score(source)
        historical = self.get_historical_score(source)

        # If we have enough historical data, blend the scores
        source_lower = source.lower().strip()
        history = self.historical_rates.get(source_lower, {'total': 0})

        if history['total'] >= 10:
            # Sufficient data to factor in historical rate
            combined = 0.6 * base + 0.4 * historical
        else:
            # Not enough history, rely more on base reputation
            combined = 0.85 * base + 0.15 * historical

        return round(min(max(combined, 0.0), 1.0), 4)

    def score_all_sources(self, articles: list) -> dict:
        """
        Update historical rates and return credibility scores for all sources.
        
        Args:
            articles: List of article dicts with 'source' and 'prediction' keys
            
        Returns:
            dict mapping source names to credibility scores
        """
        # Update historical rates
        for article in articles:
            source = article.get('source', '')
            prediction = article.get('prediction', 'UNKNOWN')
            if source and prediction in ('REAL', 'FAKE'):
                self.update_historical_rate(source, prediction)

        # Compute scores
        sources = set(a.get('source', '') for a in articles if a.get('source'))
        return {source: self.get_score(source) for source in sources}

    def get_credibility_label(self, score: float) -> str:
        """Convert numeric score to human-readable label."""
        if score >= 0.85:
            return 'Highly Credible'
        elif score >= 0.70:
            return 'Credible'
        elif score >= 0.50:
            return 'Moderate'
        elif score >= 0.30:
            return 'Low Credibility'
        else:
            return 'Unreliable'
