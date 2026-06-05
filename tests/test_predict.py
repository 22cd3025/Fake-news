"""Unit tests for prediction module."""
import pytest
from model.predict import FakeNewsPredictor


@pytest.fixture
def predictor():
    return FakeNewsPredictor()


class TestFakeNewsPredictor:
    def test_predict_returns_tuple(self, predictor):
        label, confidence = predictor.predict("Some news article text")
        assert label in ('REAL', 'FAKE', 'UNKNOWN')
        assert isinstance(confidence, float)
        assert 0.0 <= confidence <= 1.0
    
    def test_predict_empty_text(self, predictor):
        label, confidence = predictor.predict("")
        assert label == 'UNKNOWN'
        assert confidence == 0.0
    
    def test_predict_none_text(self, predictor):
        label, confidence = predictor.predict(None)
        assert label == 'UNKNOWN'
        assert confidence == 0.0
    
    def test_predict_whitespace(self, predictor):
        label, confidence = predictor.predict("   ")
        assert label == 'UNKNOWN'
        assert confidence == 0.0
    
    def test_predict_batch(self, predictor):
        texts = ["Article one", "Article two", "Article three"]
        results = predictor.predict_batch(texts)
        assert len(results) == 3
        for label, confidence in results:
            assert label in ('REAL', 'FAKE', 'UNKNOWN')
            assert isinstance(confidence, float)
    
    def test_model_info(self, predictor):
        info = predictor.get_model_info()
        assert isinstance(info, dict)
        assert 'model_name' in info
    
    def test_is_model_loaded_type(self, predictor):
        result = predictor.is_model_loaded()
        assert isinstance(result, bool)
    
    def test_dummy_predict_suspicious(self, predictor):
        """Test that the fallback dummy predictor catches suspicious text."""
        label, confidence = predictor._dummy_predict(
            "SHOCKING conspiracy exposed! You won't believe this cover-up!"
        )
        assert label == 'FAKE'
        assert confidence > 0.5
    
    def test_dummy_predict_normal(self, predictor):
        """Test that the fallback dummy predictor accepts normal text."""
        label, confidence = predictor._dummy_predict(
            "The government announced new economic policies for the fiscal year."
        )
        assert label == 'REAL'
