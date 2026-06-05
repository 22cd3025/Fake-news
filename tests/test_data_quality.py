"""Unit tests for data quality evaluation module."""
import pytest
import pandas as pd
from utils.data_quality import DataQualityEvaluator


@pytest.fixture
def evaluator():
    return DataQualityEvaluator()


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'title': ['Test Title 1', 'Test Title 2', 'Short', ''],
        'text': [
            'This is a long text body that has more than fifty characters for testing purposes.',
            'Another long text body with enough characters to pass the minimum threshold check.',
            'Short text.',
            '',
        ],
        'source': ['Reuters', 'BBC', 'CNN', 'Reuters'],
        'url': [
            'https://reuters.com/article1',
            'https://bbc.com/article2',
            'https://cnn.com/article3',
            'bad-url',
        ],
        'scraped_at': [
            '2026-04-19T10:00:00',
            '2026-04-19T11:00:00',
            '2026-04-18T10:00:00',
            '2026-04-17T10:00:00',
        ],
        'author': ['John', '', 'Jane', None],
        'date': ['2026-04-19', '', '2026-04-18', None],
        'prediction': ['REAL', 'FAKE', 'REAL', 'UNKNOWN'],
        'confidence': [0.85, 0.72, 0.91, 0.0],
    })


class TestCompleteness:
    def test_full_completeness(self, evaluator, sample_df):
        result = evaluator.measure_completeness(sample_df)
        assert 'overall' in result
        assert 'per_field' in result
        assert 0 <= result['overall'] <= 100
    
    def test_per_field_completeness(self, evaluator, sample_df):
        result = evaluator.measure_completeness(sample_df)
        per_field = result['per_field']
        assert 'title' in per_field
        assert 'url' in per_field
        # title has 3 non-empty out of 4 = 75%
        assert per_field['title'] == 75.0
    
    def test_empty_df(self, evaluator):
        result = evaluator.measure_completeness(pd.DataFrame())
        assert result['overall'] == 0.0


class TestAccuracy:
    def test_url_validation(self, evaluator, sample_df):
        result = evaluator.measure_accuracy(sample_df)
        details = result['details']
        assert 'valid_urls' in details
        # 3 out of 4 URLs start with https://
        assert details['valid_urls'] == 75.0
    
    def test_text_length(self, evaluator, sample_df):
        result = evaluator.measure_accuracy(sample_df)
        assert 'valid_text_length' in result['details']
    
    def test_empty_df(self, evaluator):
        result = evaluator.measure_accuracy(pd.DataFrame())
        assert result['overall'] == 0.0


class TestConsistency:
    def test_unique_urls(self, evaluator, sample_df):
        result = evaluator.measure_consistency(sample_df)
        assert 'unique_urls_pct' in result['details']
        assert result['details']['unique_urls_pct'] == 100.0
    
    def test_valid_predictions(self, evaluator, sample_df):
        result = evaluator.measure_consistency(sample_df)
        assert 'valid_predictions' in result['details']
        assert result['details']['valid_predictions'] == 100.0
    
    def test_valid_confidence(self, evaluator, sample_df):
        result = evaluator.measure_consistency(sample_df)
        assert 'valid_confidence' in result['details']
        assert result['details']['valid_confidence'] == 100.0


class TestOverallEvaluation:
    def test_full_evaluation(self, evaluator, sample_df):
        report = evaluator.evaluate(sample_df)
        assert 'total_records' in report
        assert 'overall_score' in report
        assert 'grade' in report
        assert 'completeness' in report
        assert 'accuracy' in report
        assert 'consistency' in report
        assert 'freshness' in report
        assert report['total_records'] == 4
        assert report['grade'] in ('A', 'B', 'C', 'D', 'F')
    
    def test_empty_evaluation(self, evaluator):
        report = evaluator.evaluate(pd.DataFrame())
        assert report['total_records'] == 0
        assert report['grade'] == 'F'
    
    def test_grade_boundaries(self, evaluator, sample_df):
        report = evaluator.evaluate(sample_df)
        score = report['overall_score']
        grade = report['grade']
        
        if score >= 90:
            assert grade == 'A'
        elif score >= 75:
            assert grade == 'B'
        elif score >= 60:
            assert grade == 'C'
        elif score >= 40:
            assert grade == 'D'
        else:
            assert grade == 'F'
