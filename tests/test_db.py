"""Unit tests for database module."""
import pytest
import os
import tempfile
from utils.db import NewsDatabase


@pytest.fixture
def db():
    """Create a temporary database for testing."""
    tmp_dir = tempfile.mkdtemp()
    db_path = os.path.join(tmp_dir, 'test_news.db')
    database = NewsDatabase(db_path)
    yield database
    # Cleanup
    if os.path.exists(db_path):
        os.remove(db_path)


@pytest.fixture
def sample_article():
    return {
        'title': 'Test Article Title',
        'text': 'This is the body of a test article with enough content.',
        'author': 'Test Author',
        'date': '2026-04-19',
        'source': 'TestSource',
        'url': 'https://test.com/article1',
        'prediction': 'REAL',
        'confidence': 0.85,
        'sentiment_polarity': 0.2,
        'sentiment_label': 'positive',
        'suspicious_keywords': '',
        'credibility_score': 0.8,
        'entities': '{"persons": ["John"]}',
        'scraped_at': '2026-04-19T10:00:00',
    }


class TestArticleCRUD:
    def test_insert_article(self, db, sample_article):
        result = db.insert_article(sample_article)
        assert result is True
    
    def test_insert_duplicate_url(self, db, sample_article):
        db.insert_article(sample_article)
        result = db.insert_article(sample_article)
        assert result is False  # Duplicate URL should be ignored
    
    def test_insert_many(self, db):
        articles = [
            {'title': f'Article {i}', 'url': f'https://test.com/{i}', 'source': 'Test'}
            for i in range(5)
        ]
        inserted = db.insert_many(articles)
        assert inserted == 5
    
    def test_get_all_articles(self, db, sample_article):
        db.insert_article(sample_article)
        df = db.get_all_articles()
        assert len(df) == 1
        assert df.iloc[0]['title'] == 'Test Article Title'
    
    def test_get_articles_empty(self, db):
        df = db.get_all_articles()
        assert len(df) == 0
    
    def test_get_articles_by_source(self, db, sample_article):
        db.insert_article(sample_article)
        df = db.get_articles_by_source('TestSource')
        assert len(df) == 1
    
    def test_get_articles_by_prediction(self, db, sample_article):
        db.insert_article(sample_article)
        df = db.get_articles_by_prediction('REAL')
        assert len(df) == 1


class TestStats:
    def test_empty_stats(self, db):
        stats = db.get_stats()
        assert stats['total_articles'] == 0
        assert stats['real_count'] == 0
        assert stats['fake_count'] == 0
    
    def test_stats_with_data(self, db):
        db.insert_article({'url': 'https://t1.com', 'prediction': 'REAL', 'source': 'A'})
        db.insert_article({'url': 'https://t2.com', 'prediction': 'FAKE', 'source': 'B'})
        db.insert_article({'url': 'https://t3.com', 'prediction': 'REAL', 'source': 'A'})
        
        stats = db.get_stats()
        assert stats['total_articles'] == 3
        assert stats['real_count'] == 2
        assert stats['fake_count'] == 1
        assert stats['source_count'] == 2


class TestPipelineRuns:
    def test_insert_pipeline_run(self, db):
        run_data = {
            'started_at': '2026-04-19T10:00:00',
            'completed_at': '2026-04-19T10:05:00',
            'articles_scraped': 50,
            'articles_stored': 45,
            'fake_count': 10,
            'real_count': 35,
            'quality_grade': 'B',
            'quality_score': 78.5,
            'duration_seconds': 300.0,
            'status': 'completed',
        }
        run_id = db.insert_pipeline_run(run_data)
        assert run_id > 0
    
    def test_get_pipeline_runs(self, db):
        db.insert_pipeline_run({
            'started_at': '2026-04-19T10:00:00',
            'articles_scraped': 50,
            'status': 'completed',
        })
        runs_df = db.get_pipeline_runs()
        assert len(runs_df) == 1


class TestAlerts:
    def test_insert_alert(self, db):
        alert = {
            'type': 'fake_news_spike',
            'severity': 'warning',
            'message': 'High fake news rate detected',
        }
        alert_id = db.insert_alert(alert)
        assert alert_id > 0
    
    def test_get_recent_alerts(self, db):
        db.insert_alert({
            'type': 'test', 'severity': 'info',
            'message': 'Test alert',
        })
        alerts_df = db.get_recent_alerts()
        assert len(alerts_df) == 1


class TestMaintenance:
    def test_clear_all(self, db, sample_article):
        db.insert_article(sample_article)
        assert db.get_stats()['total_articles'] == 1
        db.clear_all()
        assert db.get_stats()['total_articles'] == 0
    
    def test_get_db_size(self, db):
        size = db.get_db_size()
        assert isinstance(size, str)
        assert size != "0 B"  # DB file exists after table creation
    
    def test_get_sources(self, db):
        db.insert_article({'url': 'https://t1.com', 'source': 'Reuters'})
        db.insert_article({'url': 'https://t2.com', 'source': 'BBC'})
        sources = db.get_sources()
        assert 'Reuters' in sources
        assert 'BBC' in sources
