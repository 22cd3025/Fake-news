"""
Explainability Module for Fake News Detection.

Provides human-readable explanations for WHY the model predicted
FAKE or REAL for a given article. Uses:
- TF-IDF feature contribution analysis (fast, always available)
- LIME text explainer (optional, more detailed)

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import os
import joblib
import numpy as np
import logging

logger = logging.getLogger(__name__)

SAVE_DIR = os.path.join(os.path.dirname(__file__), 'saved')

# Try to import LIME (optional dependency)
try:
    from lime.lime_text import LimeTextExplainer
    LIME_AVAILABLE = True
except ImportError:
    LIME_AVAILABLE = False
    logger.info("LIME not installed. Using TF-IDF-based explanations only. Install with: pip install lime")


class PredictionExplainer:
    """
    Explains fake news predictions by identifying which words/phrases
    contributed most to the FAKE or REAL classification.
    
    Two explanation modes:
    1. TF-IDF Feature Contribution (fast, always available)
       - Multiplies the article's TF-IDF vector by model coefficients
       - Shows which words had the highest impact on the prediction
    
    2. LIME (Local Interpretable Model-agnostic Explanations)
       - Perturbs input text and observes prediction changes
       - More accurate per-prediction but slower
    
    Usage:
        explainer = PredictionExplainer()
        explanation = explainer.explain("Some article text...")
        print(explanation['top_words'])
        print(explanation['summary'])
    """
    
    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.processor = None
        self.lime_explainer = None
        self._load_resources()
    
    def _load_resources(self):
        """Load the trained model, vectorizer, and initialize explainer."""
        model_path = os.path.join(SAVE_DIR, 'fake_news_model.joblib')
        vectorizer_path = os.path.join(SAVE_DIR, 'tfidf_vectorizer.joblib')
        
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            logger.warning("Model or vectorizer not found. Explainer unavailable.")
            return
        
        self.model = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)
        
        from utils.text_processing import TextProcessor
        self.processor = TextProcessor()
        
        if LIME_AVAILABLE:
            self.lime_explainer = LimeTextExplainer(
                class_names=['FAKE', 'REAL'],
                split_expression=r'\W+',
                random_state=42
            )
    
    def is_available(self) -> bool:
        """Check if the explainer has a loaded model."""
        return self.model is not None and self.vectorizer is not None
    
    def explain_tfidf(self, text: str, top_n: int = 15) -> dict:
        """
        Explain prediction using TF-IDF feature contribution analysis.
        
        How it works:
        - Vectorize the input text using the trained TF-IDF vectorizer
        - Multiply by model coefficients to get per-word contribution
        - Positive contributions push toward REAL, negative toward FAKE
        
        Args:
            text: The article text to explain
            top_n: Number of top contributing words to return
            
        Returns:
            dict with:
                - prediction: 'REAL' or 'FAKE'
                - confidence: float 0.0–1.0
                - top_words: list of (word, contribution_score) tuples
                - fake_words: words pushing toward FAKE
                - real_words: words pushing toward REAL
                - summary: human-readable explanation string
        """
        if not self.is_available():
            return self._empty_explanation("Model not loaded")
        
        # Process and vectorize
        processed = self.processor.process(text) if self.processor else text.lower()
        features = self.vectorizer.transform([processed])
        
        # Get prediction
        prediction = self.model.predict(features)[0]
        label = 'REAL' if prediction == 1 else 'FAKE'
        
        try:
            proba = self.model.predict_proba(features)[0]
            confidence = float(max(proba))
        except AttributeError:
            confidence = 0.75
        
        # Get feature contributions
        feature_names = self.vectorizer.get_feature_names_out()
        
        if hasattr(self.model, 'coef_'):
            coefficients = self.model.coef_[0]
            # Element-wise: tfidf_value * coefficient = contribution
            tfidf_values = features.toarray()[0]
            contributions = tfidf_values * coefficients
            
            # Get non-zero contributions
            nonzero_indices = np.nonzero(contributions)[0]
            word_contributions = [
                (feature_names[i], round(float(contributions[i]), 4))
                for i in nonzero_indices
            ]
            
            # Sort by absolute value
            word_contributions.sort(key=lambda x: abs(x[1]), reverse=True)
            top_words = word_contributions[:top_n]
            
            # Separate into FAKE and REAL pushing words
            fake_words = [(w, s) for w, s in top_words if s < 0]
            real_words = [(w, s) for w, s in top_words if s > 0]
        else:
            top_words = []
            fake_words = []
            real_words = []
        
        # Generate human-readable summary
        summary = self._generate_summary(label, confidence, fake_words, real_words)
        
        return {
            'prediction': label,
            'confidence': round(confidence, 4),
            'top_words': top_words,
            'fake_words': fake_words,
            'real_words': real_words,
            'summary': summary,
            'method': 'tfidf_contribution',
        }
    
    def explain_lime(self, text: str, num_features: int = 15, num_samples: int = 500) -> dict:
        """
        Explain prediction using LIME (if available).
        
        LIME works by perturbing the input text (removing/replacing words)
        and observing how the prediction changes. This gives word-level
        importance scores that are model-agnostic.
        
        Args:
            text: The article text to explain
            num_features: Number of top features to extract
            num_samples: Number of perturbation samples (higher = more accurate but slower)
            
        Returns:
            dict similar to explain_tfidf but with LIME-derived scores
        """
        if not LIME_AVAILABLE or self.lime_explainer is None:
            return self.explain_tfidf(text, top_n=num_features)
        
        if not self.is_available():
            return self._empty_explanation("Model not loaded")
        
        def predict_fn(texts):
            """Prediction function for LIME."""
            processed = [self.processor.process(t) if self.processor else t.lower() for t in texts]
            features = self.vectorizer.transform(processed)
            try:
                return self.model.predict_proba(features)
            except AttributeError:
                # Fallback for models without predict_proba
                predictions = self.model.predict(features)
                proba = np.zeros((len(predictions), 2))
                for i, p in enumerate(predictions):
                    proba[i][p] = 0.8
                    proba[i][1-p] = 0.2
                return proba
        
        try:
            exp = self.lime_explainer.explain_instance(
                text,
                predict_fn,
                num_features=num_features,
                num_samples=num_samples,
            )
            
            # Extract LIME results
            lime_weights = exp.as_list()
            
            # Get prediction
            processed = self.processor.process(text) if self.processor else text.lower()
            features = self.vectorizer.transform([processed])
            prediction = self.model.predict(features)[0]
            label = 'REAL' if prediction == 1 else 'FAKE'
            
            try:
                proba = self.model.predict_proba(features)[0]
                confidence = float(max(proba))
            except AttributeError:
                confidence = 0.75
            
            top_words = [(word, round(float(score), 4)) for word, score in lime_weights]
            fake_words = [(w, s) for w, s in top_words if s < 0]
            real_words = [(w, s) for w, s in top_words if s > 0]
            
            summary = self._generate_summary(label, confidence, fake_words, real_words)
            
            return {
                'prediction': label,
                'confidence': round(confidence, 4),
                'top_words': top_words,
                'fake_words': fake_words,
                'real_words': real_words,
                'summary': summary,
                'method': 'lime',
            }
            
        except Exception as e:
            logger.warning(f"LIME explanation failed: {e}. Falling back to TF-IDF.")
            return self.explain_tfidf(text, top_n=num_features)
    
    def explain(self, text: str, method: str = 'auto', top_n: int = 15) -> dict:
        """
        Main explanation interface. Auto-selects the best available method.
        
        Args:
            text: Article text to explain
            method: 'auto', 'tfidf', or 'lime'
            top_n: Number of important words to return
            
        Returns:
            Explanation dict
        """
        if not text or not text.strip():
            return self._empty_explanation("Empty text provided")
        
        if method == 'lime' and LIME_AVAILABLE:
            return self.explain_lime(text, num_features=top_n)
        elif method == 'tfidf' or not LIME_AVAILABLE:
            return self.explain_tfidf(text, top_n=top_n)
        else:
            # Auto: use LIME if available and text is short, TF-IDF for long texts
            if LIME_AVAILABLE and len(text.split()) < 500:
                return self.explain_lime(text, num_features=top_n)
            else:
                return self.explain_tfidf(text, top_n=top_n)
    
    def _generate_summary(self, label: str, confidence: float, 
                          fake_words: list, real_words: list) -> str:
        """Generate a human-readable explanation summary."""
        summary_parts = [
            f"This article was classified as **{label}** with {confidence:.1%} confidence."
        ]
        
        if label == 'FAKE':
            if fake_words:
                top_fake = [w for w, _ in fake_words[:5]]
                summary_parts.append(
                    f"Key signals pushing toward FAKE: {', '.join(top_fake)}."
                )
            if real_words:
                top_real = [w for w, _ in real_words[:3]]
                summary_parts.append(
                    f"Some credibility signals found: {', '.join(top_real)}."
                )
        else:
            if real_words:
                top_real = [w for w, _ in real_words[:5]]
                summary_parts.append(
                    f"Key credibility signals: {', '.join(top_real)}."
                )
            if fake_words:
                top_fake = [w for w, _ in fake_words[:3]]
                summary_parts.append(
                    f"Minor concerns detected: {', '.join(top_fake)}."
                )
        
        return " ".join(summary_parts)
    
    def _empty_explanation(self, reason: str) -> dict:
        """Return an empty explanation dict."""
        return {
            'prediction': 'UNKNOWN',
            'confidence': 0.0,
            'top_words': [],
            'fake_words': [],
            'real_words': [],
            'summary': f"Explanation unavailable: {reason}",
            'method': 'none',
        }


# Module-level singleton for easy import
_explainer_instance = None

def get_explainer() -> PredictionExplainer:
    """Get or create the singleton PredictionExplainer instance."""
    global _explainer_instance
    if _explainer_instance is None:
        _explainer_instance = PredictionExplainer()
    return _explainer_instance


if __name__ == '__main__':
    explainer = PredictionExplainer()
    
    test_texts = [
        "The government announced new economic policies aimed at reducing inflation rates according to official data.",
        "SHOCKING: Secret plot to control citizens through vaccines EXPOSED! They don't want you to know the truth!",
    ]
    
    for text in test_texts:
        print("\n" + "=" * 60)
        print(f"Text: {text[:80]}...")
        result = explainer.explain(text)
        print(f"Prediction: {result['prediction']} ({result['confidence']:.1%})")
        print(f"Method: {result['method']}")
        print(f"Summary: {result['summary']}")
        print(f"\nTop contributing words:")
        for word, score in result['top_words'][:10]:
            direction = "→ REAL" if score > 0 else "→ FAKE"
            print(f"  {word:20s} {score:+.4f} {direction}")
