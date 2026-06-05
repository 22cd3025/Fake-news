"""
Fake News Alert System.

Detects anomalies and spikes in fake news predictions.
Monitors trends and triggers alerts when thresholds are exceeded.

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class AlertSystem:
    """
    Monitors fake news predictions and generates alerts for:
    - Fake news spikes (sudden increase in fake articles detected)
    - Source credibility drops
    - Data quality degradation
    - Pipeline failures
    
    Usage:
        alerts = AlertSystem()
        new_alerts = alerts.check_fake_news_spike(articles)
    """
    
    # Alert severity levels
    INFO = 'info'
    WARNING = 'warning'
    CRITICAL = 'critical'
    
    def __init__(self, fake_threshold: float = 0.5, min_articles: int = 5):
        """
        Args:
            fake_threshold: Fraction of FAKE articles that triggers an alert (0.0–1.0)
            min_articles: Minimum number of articles needed to evaluate
        """
        self.fake_threshold = fake_threshold
        self.min_articles = min_articles
        self.alert_history = []
    
    def check_fake_news_spike(self, articles: list) -> list:
        """
        Check if the current batch of articles has a high fake news rate.
        
        Args:
            articles: List of article dicts with 'prediction' key
            
        Returns:
            List of alert dicts
        """
        alerts = []
        
        if len(articles) < self.min_articles:
            return alerts
        
        total = len(articles)
        fake_count = sum(1 for a in articles if a.get('prediction') == 'FAKE')
        fake_rate = fake_count / total
        
        if fake_rate >= self.fake_threshold:
            severity = self.CRITICAL if fake_rate >= 0.7 else self.WARNING
            alert = {
                'type': 'fake_news_spike',
                'severity': severity,
                'message': f"⚠️ High fake news rate detected: {fake_rate:.0%} ({fake_count}/{total} articles)",
                'fake_rate': round(fake_rate, 4),
                'fake_count': fake_count,
                'total_count': total,
                'timestamp': datetime.now().isoformat(),
            }
            alerts.append(alert)
            self.alert_history.append(alert)
            logger.warning(alert['message'])
        
        return alerts
    
    def check_source_anomaly(self, source: str, articles: list) -> list:
        """
        Check if a specific source has unusually high fake news rate.
        """
        alerts = []
        source_articles = [a for a in articles if a.get('source') == source]
        
        if len(source_articles) < 3:
            return alerts
        
        fake_count = sum(1 for a in source_articles if a.get('prediction') == 'FAKE')
        fake_rate = fake_count / len(source_articles)
        
        if fake_rate >= 0.6:
            alert = {
                'type': 'source_anomaly',
                'severity': self.WARNING,
                'message': f"⚠️ Source '{source}' has high fake rate: {fake_rate:.0%}",
                'source': source,
                'fake_rate': round(fake_rate, 4),
                'timestamp': datetime.now().isoformat(),
            }
            alerts.append(alert)
            self.alert_history.append(alert)
        
        return alerts
    
    def check_pipeline_health(self, run_result: dict) -> list:
        """
        Check pipeline run results for anomalies.
        """
        alerts = []
        
        # Check if scraping returned no data
        articles_scraped = run_result.get('articles_scraped', 0)
        if articles_scraped == 0:
            alert = {
                'type': 'pipeline_failure',
                'severity': self.CRITICAL,
                'message': "🚨 Pipeline scraped 0 articles! All scrapers may be failing.",
                'timestamp': datetime.now().isoformat(),
            }
            alerts.append(alert)
            self.alert_history.append(alert)
        elif articles_scraped < 5:
            alert = {
                'type': 'pipeline_degraded',
                'severity': self.WARNING,
                'message': f"⚠️ Pipeline only scraped {articles_scraped} articles. Some sources may be down.",
                'timestamp': datetime.now().isoformat(),
            }
            alerts.append(alert)
            self.alert_history.append(alert)
        
        # Check data quality
        quality_score = run_result.get('quality_score', 100)
        if quality_score < 40:
            alert = {
                'type': 'quality_degradation',
                'severity': self.WARNING,
                'message': f"⚠️ Data quality score dropped to {quality_score:.0f}%",
                'quality_score': quality_score,
                'timestamp': datetime.now().isoformat(),
            }
            alerts.append(alert)
            self.alert_history.append(alert)
        
        return alerts
    
    def get_recent_alerts(self, hours: int = 24) -> list:
        """Get alerts from the last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        recent = []
        for alert in self.alert_history:
            try:
                alert_time = datetime.fromisoformat(alert['timestamp'])
                if alert_time >= cutoff:
                    recent.append(alert)
            except (ValueError, KeyError):
                continue
        return recent
    
    def get_alert_summary(self) -> dict:
        """Get summary of all historical alerts."""
        return {
            'total_alerts': len(self.alert_history),
            'critical': sum(1 for a in self.alert_history if a.get('severity') == self.CRITICAL),
            'warnings': sum(1 for a in self.alert_history if a.get('severity') == self.WARNING),
            'info': sum(1 for a in self.alert_history if a.get('severity') == self.INFO),
        }
