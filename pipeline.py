"""
Data Pipeline for Fake News Detection — Production Grade.

End-to-end flow:
  Scrape → Clean → Predict → Explain → Sentiment → NER → Dedup → Credibility → Store → Quality → Alerts

Features:
- Per-stage timing and error tracking
- Pipeline run history stored in database
- Named Entity Recognition
- Fake news spike alerting
- Comprehensive logging

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import time
import logging
from datetime import datetime

from scrapers.config import SITE_CONFIGS
from scrapers.static_scraper import StaticScraper
from scrapers.dynamic_scraper import DynamicScraper
from model.predict import FakeNewsPredictor
from utils.text_processing import TextProcessor
from utils.sentiment import SentimentAnalyzer
from utils.deduplication import DuplicateDetector
from utils.data_quality import DataQualityEvaluator
from utils.db import NewsDatabase
from utils.credibility import CredibilityScorer
from utils.alerts import AlertSystem

# Optional NER support
try:
    from utils.ner_extractor import NERExtractor
    NER_AVAILABLE = True
except ImportError:
    NER_AVAILABLE = False

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('Pipeline')


class FakeNewsPipeline:
    """
    Orchestrates the entire fake news detection pipeline.
    
    Flow:
        10 News Websites
              ↓
        Scrapers (Static + Dynamic)
              ↓
        Text Cleaning & Preprocessing
              ↓
        Fake News ML Model Prediction
              ↓
        Sentiment Analysis
              ↓
        Named Entity Recognition (NEW)
              ↓
        Duplicate Detection
              ↓
        Source Credibility Scoring
              ↓
        SQLite Database Storage
              ↓
        Data Quality Report
              ↓
        Alert Check (NEW)
              ↓
        Pipeline Run History (NEW)
              ↓
        Streamlit Dashboard
    
    Usage:
        pipeline = FakeNewsPipeline()
        results = pipeline.run()
    """

    def __init__(self, db_path: str = 'data/news.db'):
        """Initialize all pipeline components."""
        logger.info("Initializing Fake News Detection Pipeline...")

        self.static_scraper = StaticScraper()
        self.dynamic_scraper = DynamicScraper()
        self.predictor = FakeNewsPredictor()
        self.text_processor = TextProcessor()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.duplicate_detector = DuplicateDetector()
        self.quality_evaluator = DataQualityEvaluator()
        self.db = NewsDatabase(db_path)
        self.credibility_scorer = CredibilityScorer()
        self.alert_system = AlertSystem()
        
        # Optional NER
        self.ner_extractor = NERExtractor() if NER_AVAILABLE else None
        
        # Pipeline run tracking
        self.stage_timings = {}
        self.errors = []

        logger.info("✓ Pipeline initialized successfully")

    def _time_stage(self, stage_name: str):
        """Context manager-style timer for pipeline stages."""
        class StageTimer:
            def __init__(self, name, timings):
                self.name = name
                self.timings = timings
                self.start = None
            
            def __enter__(self):
                self.start = time.time()
                return self
            
            def __exit__(self, *args):
                elapsed = round(time.time() - self.start, 2)
                self.timings[self.name] = elapsed
                logger.info(f"  ⏱️  {self.name}: {elapsed:.2f}s")
        
        return StageTimer(stage_name, self.stage_timings)

    def scrape_all_sites(self) -> list:
        """
        Stage 1: Scrape all configured news websites.
        
        Returns:
            List of raw article dicts
        """
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 1: WEB SCRAPING")
        logger.info("=" * 50)

        all_articles = []

        for site_key, config in SITE_CONFIGS.items():
            try:
                site_type = config.get('type', 'static')
                site_name = config.get('name', site_key)

                logger.info(f"\n--- Scraping {site_name} ({site_type}) ---")

                if site_type == 'static':
                    articles = self.static_scraper.scrape_site(config)
                elif site_type == 'rss':
                    # Future: RSS scraper support
                    continue
                else:
                    articles = self.dynamic_scraper.scrape_site(config)

                all_articles.extend(articles)
                logger.info(f"✓ {site_name}: {len(articles)} articles")

            except Exception as e:
                error_msg = f"Error scraping {site_key}: {e}"
                logger.error(f"✗ {error_msg}")
                self.errors.append(error_msg)
                continue

        logger.info(f"\nScraping complete: {len(all_articles)} articles total")
        return all_articles

    def clean_articles(self, articles: list) -> list:
        """Stage 2: Clean and preprocess article text."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 2: DATA CLEANING")
        logger.info("=" * 50)

        cleaned = []
        for article in articles:
            try:
                article['title'] = self.text_processor.clean(article.get('title', ''))
                article['text_clean'] = self.text_processor.process(article.get('text', ''))

                # Find suspicious keywords in original text
                suspicious = self.text_processor.find_suspicious_keywords(
                    article.get('title', '') + ' ' + article.get('text', '')
                )
                article['suspicious_keywords'] = ', '.join(suspicious)
                cleaned.append(article)

            except Exception as e:
                logger.warning(f"Error cleaning article: {e}")
                continue

        logger.info(f"✓ Cleaned {len(cleaned)} articles")
        return cleaned

    def predict_articles(self, articles: list) -> list:
        """Stage 3: Run fake news prediction on each article."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 3: FAKE NEWS PREDICTION")
        logger.info("=" * 50)

        for article in articles:
            try:
                combined_text = f"{article.get('title', '')} {article.get('text', '')}"
                label, confidence = self.predictor.predict(combined_text)
                article['prediction'] = label
                article['confidence'] = confidence
            except Exception as e:
                logger.warning(f"Prediction error: {e}")
                article['prediction'] = 'UNKNOWN'
                article['confidence'] = 0.0

        real_count = sum(1 for a in articles if a['prediction'] == 'REAL')
        fake_count = sum(1 for a in articles if a['prediction'] == 'FAKE')
        logger.info(f"✓ Predictions: {real_count} REAL, {fake_count} FAKE")

        return articles

    def analyze_sentiment(self, articles: list) -> list:
        """Stage 4: Run sentiment analysis on each article."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 4: SENTIMENT ANALYSIS")
        logger.info("=" * 50)

        for article in articles:
            try:
                text = article.get('text', '') or article.get('title', '')
                sentiment = self.sentiment_analyzer.analyze(text)
                article['sentiment_polarity'] = sentiment['polarity']
                article['sentiment_label'] = sentiment['label']
            except Exception as e:
                logger.warning(f"Sentiment error: {e}")
                article['sentiment_polarity'] = 0.0
                article['sentiment_label'] = 'neutral'

        pos = sum(1 for a in articles if a.get('sentiment_label') == 'positive')
        neg = sum(1 for a in articles if a.get('sentiment_label') == 'negative')
        neu = sum(1 for a in articles if a.get('sentiment_label') == 'neutral')
        logger.info(f"✓ Sentiment: {pos} positive, {neg} negative, {neu} neutral")

        return articles

    def extract_entities(self, articles: list) -> list:
        """Stage 5: Named Entity Recognition (NEW)."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 5: NAMED ENTITY RECOGNITION")
        logger.info("=" * 50)

        if not self.ner_extractor or not self.ner_extractor.available:
            logger.info("NER not available (spaCy not installed). Skipping.")
            for article in articles:
                article['entities'] = ''
            return articles

        for article in articles:
            try:
                text = article.get('text', '') or article.get('title', '')
                entities_json = self.ner_extractor.extract_to_json(text)
                article['entities'] = entities_json
            except Exception as e:
                logger.warning(f"NER error: {e}")
                article['entities'] = ''

        logger.info(f"✓ Extracted entities from {len(articles)} articles")
        return articles

    def detect_duplicates(self, articles: list) -> list:
        """Stage 6: Detect duplicate articles across sources."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 6: DUPLICATE DETECTION")
        logger.info("=" * 50)

        if len(articles) < 2:
            logger.info("Not enough articles for duplicate detection")
            return articles

        groups = self.duplicate_detector.find_duplicates(articles)

        if groups:
            logger.info(f"Found {len(groups)} groups of similar articles:")
            for i, group in enumerate(groups):
                sources = [articles[idx].get('source', '') for idx in group]
                logger.info(f"  Group {i + 1}: {sources}")
                for idx in group:
                    articles[idx]['duplicate_group'] = i + 1
        else:
            logger.info("No duplicate articles found")

        return articles

    def score_credibility(self, articles: list) -> list:
        """Stage 7: Score source credibility."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 7: CREDIBILITY SCORING")
        logger.info("=" * 50)

        scores = self.credibility_scorer.score_all_sources(articles)

        for article in articles:
            source = article.get('source', '')
            article['credibility_score'] = scores.get(source, 0.5)

        for source, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            label = self.credibility_scorer.get_credibility_label(score)
            logger.info(f"  {source}: {score:.2f} ({label})")

        return articles

    def store_results(self, articles: list) -> int:
        """Stage 8: Store results in SQLite database."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 8: STORING RESULTS")
        logger.info("=" * 50)

        inserted = self.db.insert_many(articles)
        logger.info(f"✓ Stored {inserted} new articles (out of {len(articles)} scraped)")

        stats = self.db.get_stats()
        logger.info(f"  Total in DB: {stats['total_articles']}")

        return inserted

    def generate_quality_report(self) -> dict:
        """Stage 9: Generate data quality report."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 9: DATA QUALITY REPORT")
        logger.info("=" * 50)

        df = self.db.get_all_articles()
        report = self.quality_evaluator.evaluate(df)

        logger.info(f"  Total Records: {report['total_records']}")
        logger.info(f"  Overall Score: {report['overall_score']:.1f}%")
        logger.info(f"  Grade: {report['grade']}")
        logger.info(f"  Completeness: {report['completeness']['overall']:.1f}%")
        logger.info(f"  Accuracy: {report['accuracy']['overall']:.1f}%")
        logger.info(f"  Consistency: {report['consistency']['overall']:.1f}%")
        logger.info(f"  Freshness: {report['freshness']['overall']:.1f}%")

        return report

    def check_alerts(self, articles: list) -> list:
        """Stage 10: Check for alerts and anomalies (NEW)."""
        logger.info("\n" + "=" * 50)
        logger.info("STAGE 10: ALERT CHECK")
        logger.info("=" * 50)

        all_alerts = []
        
        # Check for fake news spikes
        spike_alerts = self.alert_system.check_fake_news_spike(articles)
        all_alerts.extend(spike_alerts)
        
        # Check per-source anomalies
        sources = set(a.get('source', '') for a in articles if a.get('source'))
        for source in sources:
            source_alerts = self.alert_system.check_source_anomaly(source, articles)
            all_alerts.extend(source_alerts)
        
        # Store alerts in database
        for alert in all_alerts:
            self.db.insert_alert(alert)
        
        if all_alerts:
            logger.warning(f"⚠️  {len(all_alerts)} alerts generated!")
            for alert in all_alerts:
                logger.warning(f"  [{alert['severity'].upper()}] {alert['message']}")
        else:
            logger.info("✓ No alerts — all systems normal")

        return all_alerts

    def run(self) -> dict:
        """
        Execute the complete pipeline with timing and history tracking.
        
        Returns:
            dict with summary of the pipeline run
        """
        run_start = datetime.now()
        start_time = time.time()
        self.stage_timings = {}
        self.errors = []
        
        logger.info("\n" + "🚀" * 20)
        logger.info("  STARTING FAKE NEWS DETECTION PIPELINE")
        logger.info("  import antigravity  # Defying misinformation! 🚀")
        logger.info("🚀" * 20)

        # ── Run all stages with timing ──
        with self._time_stage("Scraping"):
            articles = self.scrape_all_sites()

        if not articles:
            logger.warning("No articles scraped. Pipeline ending early.")
            # Still record the failed run
            run_data = {
                'started_at': run_start.isoformat(),
                'completed_at': datetime.now().isoformat(),
                'articles_scraped': 0,
                'articles_stored': 0,
                'status': 'no_data',
                'errors': self.errors,
                'duration_seconds': round(time.time() - start_time, 1),
                'stage_timings': self.stage_timings,
            }
            self.db.insert_pipeline_run(run_data)
            
            # Check pipeline health alert
            self.alert_system.check_pipeline_health(run_data)
            
            return {'status': 'no_data', 'articles_scraped': 0}

        with self._time_stage("Cleaning"):
            articles = self.clean_articles(articles)
        
        with self._time_stage("Prediction"):
            articles = self.predict_articles(articles)
        
        with self._time_stage("Sentiment"):
            articles = self.analyze_sentiment(articles)
        
        with self._time_stage("NER"):
            articles = self.extract_entities(articles)
        
        with self._time_stage("Deduplication"):
            articles = self.detect_duplicates(articles)
        
        with self._time_stage("Credibility"):
            articles = self.score_credibility(articles)
        
        with self._time_stage("Storage"):
            inserted = self.store_results(articles)
        
        with self._time_stage("Quality"):
            quality_report = self.generate_quality_report()
        
        with self._time_stage("Alerts"):
            alerts = self.check_alerts(articles)

        elapsed = time.time() - start_time
        
        # ── Calculate stats ──
        fake_count = sum(1 for a in articles if a.get('prediction') == 'FAKE')
        real_count = sum(1 for a in articles if a.get('prediction') == 'REAL')
        unknown_count = len(articles) - fake_count - real_count

        # ── Store pipeline run history ──
        run_data = {
            'started_at': run_start.isoformat(),
            'completed_at': datetime.now().isoformat(),
            'articles_scraped': len(articles),
            'articles_stored': inserted,
            'fake_count': fake_count,
            'real_count': real_count,
            'unknown_count': unknown_count,
            'quality_grade': quality_report['grade'],
            'quality_score': quality_report['overall_score'],
            'duration_seconds': round(elapsed, 1),
            'errors': self.errors,
            'stage_timings': self.stage_timings,
            'status': 'completed',
        }
        self.db.insert_pipeline_run(run_data)

        summary = {
            'status': 'success',
            'articles_scraped': len(articles),
            'articles_stored': inserted,
            'fake_count': fake_count,
            'real_count': real_count,
            'quality_grade': quality_report['grade'],
            'quality_score': quality_report['overall_score'],
            'elapsed_seconds': round(elapsed, 1),
            'stage_timings': self.stage_timings,
            'alerts': len(alerts),
            'errors': len(self.errors),
            'timestamp': datetime.now().isoformat(),
        }

        logger.info("\n" + "=" * 50)
        logger.info("  PIPELINE COMPLETE!")
        logger.info("=" * 50)
        logger.info(f"  Articles scraped:  {summary['articles_scraped']}")
        logger.info(f"  Articles stored:   {summary['articles_stored']}")
        logger.info(f"  Fake / Real:       {fake_count} / {real_count}")
        logger.info(f"  Quality grade:     {summary['quality_grade']}")
        logger.info(f"  Alerts:            {summary['alerts']}")
        logger.info(f"  Time elapsed:      {summary['elapsed_seconds']}s")
        logger.info(f"  Stage timings:     {self.stage_timings}")
        logger.info("=" * 50)

        return summary

    def cleanup(self):
        """Release resources (close Selenium driver, etc.)."""
        try:
            self.dynamic_scraper.close()
        except Exception:
            pass
