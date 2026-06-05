"""
Prediction Module for Fake News Detection.
Loads trained model and provides a simple prediction interface.
"""

import os
import joblib
from utils.text_processing import TextProcessor


# Path to saved model artifacts
SAVE_DIR = os.path.join(os.path.dirname(__file__), 'saved')


class FakeNewsPredictor:
    """
    Predicts whether a news article is REAL or FAKE.
    
    Loads a pre-trained model and TF-IDF vectorizer, then provides
    a simple predict() interface.
    
    Usage:
        predictor = FakeNewsPredictor()
        label, confidence = predictor.predict("Some news article text...")
        # label = 'REAL' or 'FAKE'
        # confidence = 0.0 to 1.0
    """

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.metadata = None
        self.processor = TextProcessor()
        self._load_model()

    def _load_model(self):
        """Load the trained model, vectorizer, and metadata from disk."""
        model_path = os.path.join(SAVE_DIR, 'fake_news_model.joblib')
        vectorizer_path = os.path.join(SAVE_DIR, 'tfidf_vectorizer.joblib')
        metadata_path = os.path.join(SAVE_DIR, 'model_metadata.joblib')

        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            print("⚠️  Trained model not found! Please run training first:")
            print("   python -m model.train")
            print("   Using dummy predictions until model is trained.")
            return

        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)

        if os.path.exists(metadata_path):
            self.metadata = joblib.load(metadata_path)
            print(f"✓ Loaded model: {self.metadata.get('model_name', 'Unknown')}")
            print(f"  Accuracy: {self.metadata.get('accuracy', 'N/A')}")

    def predict(self, text: str) -> tuple:
        """
        Predict if a text is REAL or FAKE news.
        
        Args:
            text: The news article text or headline
            
        Returns:
            Tuple of (label, confidence):
                - label: 'REAL' or 'FAKE'
                - confidence: float between 0.0 and 1.0
        """
        if not text or not text.strip():
            return 'UNKNOWN', 0.0

        if self.model is None or self.vectorizer is None:
            return self._dummy_predict(text)

        # Preprocess the text
        processed = self.processor.process(text)

        # Vectorize
        features = self.vectorizer.transform([processed])

        # Predict
        prediction = self.model.predict(features)[0]

        # Get confidence (probability of the predicted class)
        try:
            probabilities = self.model.predict_proba(features)[0]
            confidence = float(max(probabilities))
        except AttributeError:
            confidence = 0.75  # Fallback if model doesn't support predict_proba

        label = 'REAL' if prediction == 1 else 'FAKE'
        return label, round(confidence, 4)

    def predict_batch(self, texts: list) -> list:
        """
        Predict labels for a batch of texts.
        
        Args:
            texts: List of news texts
            
        Returns:
            List of (label, confidence) tuples
        """
        return [self.predict(text) for text in texts]

    def _dummy_predict(self, text: str) -> tuple:
        """
        Fallback prediction when model is not trained.
        Uses simple heuristics based on suspicious keyword patterns.
        """
        text_lower = text.lower()
        suspicious_patterns = [
            'shocking', 'unbelievable', 'you won\'t believe',
            'secret', 'conspiracy', 'exposed', 'bombshell',
            'urgent', 'banned', 'censored', 'miracle cure',
            'they don\'t want you to know', 'cover-up',
        ]

        match_count = sum(1 for pattern in suspicious_patterns if pattern in text_lower)

        if match_count >= 2:
            return 'FAKE', 0.7
        elif match_count == 1:
            return 'FAKE', 0.55
        else:
            return 'REAL', 0.6

    def is_model_loaded(self) -> bool:
        """Check if a trained model is loaded."""
        return self.model is not None and self.vectorizer is not None

    def get_model_info(self) -> dict:
        """Get information about the loaded model."""
        if self.metadata:
            return self.metadata
        return {
            'model_name': 'Not loaded',
            'accuracy': 'N/A',
            'status': 'Model not trained yet'
        }
