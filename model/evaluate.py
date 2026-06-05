"""
Model Evaluation Module for Fake News Detection.

Provides standalone evaluation, comparison, and visualization of trained models.
Generates confusion matrices, ROC curves, and feature importance charts.

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_curve, auc, accuracy_score, f1_score
)

SAVE_DIR = os.path.join(os.path.dirname(__file__), 'saved')


def load_training_report() -> dict:
    """Load the training report JSON from model/saved/."""
    report_path = os.path.join(SAVE_DIR, 'training_report.json')
    if not os.path.exists(report_path):
        return None
    with open(report_path, 'r') as f:
        return json.load(f)


def load_model_comparison() -> pd.DataFrame:
    """Load model comparison CSV as a DataFrame."""
    csv_path = os.path.join(SAVE_DIR, 'model_comparison.csv')
    if not os.path.exists(csv_path):
        return pd.DataFrame()
    return pd.read_csv(csv_path)


def get_feature_importance(top_n: int = 30) -> dict:
    """
    Extract top N most important features (words) from the trained model.
    
    Works with Logistic Regression and other linear models that expose
    coefficients. For tree-based models, uses feature_importances_.
    
    Returns:
        dict with 'fake_indicators' and 'real_indicators' lists,
        each containing (word, importance) tuples
    """
    model_path = os.path.join(SAVE_DIR, 'fake_news_model.joblib')
    vectorizer_path = os.path.join(SAVE_DIR, 'tfidf_vectorizer.joblib')
    
    if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
        return {'fake_indicators': [], 'real_indicators': []}
    
    model = joblib.load(model_path)
    vectorizer = joblib.load(vectorizer_path)
    feature_names = vectorizer.get_feature_names_out()
    
    # Try to get coefficients (linear models)
    if hasattr(model, 'coef_'):
        coefficients = model.coef_[0]
        
        # Top FAKE indicators (most negative coefficients → class 0 = FAKE)
        fake_indices = np.argsort(coefficients)[:top_n]
        fake_indicators = [
            (feature_names[i], round(float(coefficients[i]), 4))
            for i in fake_indices
        ]
        
        # Top REAL indicators (most positive coefficients → class 1 = REAL)
        real_indices = np.argsort(coefficients)[-top_n:][::-1]
        real_indicators = [
            (feature_names[i], round(float(coefficients[i]), 4))
            for i in real_indices
        ]
        
    elif hasattr(model, 'feature_importances_'):
        # Tree-based models
        importances = model.feature_importances_
        top_indices = np.argsort(importances)[-top_n*2:][::-1]
        
        fake_indicators = [
            (feature_names[i], round(float(importances[i]), 4))
            for i in top_indices[:top_n]
        ]
        real_indicators = [
            (feature_names[i], round(float(importances[i]), 4))
            for i in top_indices[top_n:]
        ]
    else:
        fake_indicators = []
        real_indicators = []
    
    return {
        'fake_indicators': fake_indicators,
        'real_indicators': real_indicators,
    }


def get_confusion_matrix_data() -> dict:
    """
    Get confusion matrix data from the training report.
    
    Returns:
        dict with 'matrix' (2x2 list), 'labels' (class names)
    """
    report = load_training_report()
    if not report:
        return None
    
    best_model = report.get('best_model', '')
    comparison = report.get('comparison', {})
    
    if best_model in comparison:
        cm = comparison[best_model]['test_metrics'].get('confusion_matrix', [[0,0],[0,0]])
        return {
            'matrix': cm,
            'labels': ['FAKE', 'REAL'],
            'model_name': best_model,
        }
    return None


def get_all_model_metrics() -> list:
    """
    Get metrics for all trained models for dashboard comparison.
    
    Returns:
        List of dicts, each with model_name and various metrics
    """
    report = load_training_report()
    if not report:
        return []
    
    metrics_list = []
    for model_name, data in report.get('comparison', {}).items():
        test = data.get('test_metrics', {})
        cv = data.get('cross_validation', {})
        
        metrics_list.append({
            'model_name': model_name,
            'test_accuracy': test.get('accuracy', 0),
            'test_f1': test.get('f1_score', 0),
            'test_precision': test.get('precision', 0),
            'test_recall': test.get('recall', 0),
            'test_roc_auc': test.get('roc_auc', 0),
            'cv_accuracy_mean': cv.get('accuracy', {}).get('mean', 0),
            'cv_accuracy_std': cv.get('accuracy', {}).get('std', 0),
            'cv_f1_mean': cv.get('f1_weighted', {}).get('mean', 0),
            'cv_f1_std': cv.get('f1_weighted', {}).get('std', 0),
            'confusion_matrix': test.get('confusion_matrix', []),
            'is_best': model_name == report.get('best_model', ''),
        })
    
    return metrics_list


def get_dataset_info() -> dict:
    """Get dataset statistics from the training report."""
    report = load_training_report()
    if not report:
        return {}
    return report.get('dataset_info', {})


if __name__ == '__main__':
    print("=" * 60)
    print("  MODEL EVALUATION REPORT")
    print("=" * 60)
    
    report = load_training_report()
    if report:
        print(f"\n  Best Model: {report['best_model']}")
        print(f"  Trained at: {report['trained_at']}")
        
        print("\n  Model Comparison:")
        comparison_df = load_model_comparison()
        if not comparison_df.empty:
            print(comparison_df.to_string(index=False))
        
        print("\n  Feature Importance (top 10):")
        features = get_feature_importance(top_n=10)
        print("\n  FAKE indicators:")
        for word, score in features['fake_indicators']:
            print(f"    {word:25s} → {score:+.4f}")
        print("\n  REAL indicators:")
        for word, score in features['real_indicators']:
            print(f"    {word:25s} → {score:+.4f}")
    else:
        print("  No training report found. Run training first: python main.py --train")
