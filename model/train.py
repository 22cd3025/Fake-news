"""
Model Training Module for Fake News Detection — Production Grade.

Trains and compares FOUR classifiers:
1. Logistic Regression (fast, interpretable)
2. Multinomial Naive Bayes (text classification baseline)
3. Random Forest (ensemble method)
4. SGD Classifier (scalable linear model)

Uses TF-IDF vectorization, 5-fold cross-validation, and comprehensive
evaluation metrics. Saves the best model + vectorizer + full training report.

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import os
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from sklearn.model_selection import (
    train_test_split, StratifiedKFold, cross_validate
)
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, accuracy_score, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score
)

from model.download_real_dataset import prepare_dataset
from utils.text_processing import TextProcessor


# Where to save trained models
SAVE_DIR = os.path.join(os.path.dirname(__file__), 'saved')


def get_models():
    """
    Returns a dictionary of models to train and compare.
    
    Each model is configured with production-ready hyperparameters.
    """
    return {
        'Logistic Regression': LogisticRegression(
            max_iter=1000,
            C=1.0,
            solver='lbfgs',
            random_state=42,
            n_jobs=-1
        ),
        'Naive Bayes': MultinomialNB(
            alpha=0.1
        ),
        'Random Forest': RandomForestClassifier(
            n_estimators=200,
            max_depth=50,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1
        ),
        'SGD Classifier': SGDClassifier(
            loss='modified_huber',  # Gives probability estimates
            max_iter=1000,
            random_state=42,
            n_jobs=-1
        ),
    }


def evaluate_model(model, X_test, y_test, model_name: str) -> dict:
    """
    Comprehensive model evaluation with multiple metrics.
    
    Returns:
        dict with accuracy, precision, recall, f1, roc_auc, confusion_matrix,
        and classification_report
    """
    y_pred = model.predict(X_test)
    
    # Get probabilities for ROC-AUC (not all models support this)
    try:
        y_proba = model.predict_proba(X_test)[:, 1]
        roc_auc = roc_auc_score(y_test, y_proba)
    except (AttributeError, IndexError):
        try:
            y_decision = model.decision_function(X_test)
            roc_auc = roc_auc_score(y_test, y_decision)
        except AttributeError:
            roc_auc = 0.0
    
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    cm = confusion_matrix(y_test, y_pred)
    report = classification_report(
        y_test, y_pred,
        target_names=['FAKE (0)', 'REAL (1)'],
        digits=4,
        output_dict=True
    )
    report_text = classification_report(
        y_test, y_pred,
        target_names=['FAKE (0)', 'REAL (1)'],
        digits=4
    )
    
    return {
        'model_name': model_name,
        'accuracy': round(accuracy, 4),
        'precision': round(precision, 4),
        'recall': round(recall, 4),
        'f1_score': round(f1, 4),
        'roc_auc': round(roc_auc, 4),
        'confusion_matrix': cm.tolist(),
        'classification_report': report,
        'classification_report_text': report_text,
    }


def cross_validate_model(model, X, y, model_name: str, cv=5) -> dict:
    """
    Perform stratified k-fold cross-validation.
    
    Returns:
        dict with mean and std of accuracy, f1, precision, recall across folds
    """
    print(f"\n  📊 Running {cv}-fold cross-validation for {model_name}...")
    
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    
    scoring = ['accuracy', 'f1_weighted', 'precision_weighted', 'recall_weighted']
    
    cv_results = cross_validate(
        model, X, y,
        cv=skf,
        scoring=scoring,
        return_train_score=False,
        n_jobs=-1
    )
    
    result = {}
    for metric in scoring:
        key = f'test_{metric}'
        result[metric] = {
            'mean': round(float(np.mean(cv_results[key])), 4),
            'std': round(float(np.std(cv_results[key])), 4),
            'per_fold': [round(float(v), 4) for v in cv_results[key]],
        }
    
    print(f"     Accuracy:  {result['accuracy']['mean']:.4f} ± {result['accuracy']['std']:.4f}")
    print(f"     F1 Score:  {result['f1_weighted']['mean']:.4f} ± {result['f1_weighted']['std']:.4f}")
    
    return result


def train_model(dataset_path: str = 'data/fake_news_dataset.csv'):
    """
    Train fake news detection models and save the best one.
    
    Production Pipeline:
    1. Load & preprocess dataset
    2. TF-IDF vectorization
    3. Train/Validation/Test split (60/20/20)
    4. Train 4 models with cross-validation
    5. Evaluate all models on held-out test set
    6. Compare and select best model
    7. Save best model + vectorizer + comprehensive report
    
    Args:
        dataset_path: Path to the training CSV
        
    Returns:
        dict with training results and metrics
    """
    print("\n" + "=" * 70)
    print("  🧠 FAKE NEWS DETECTION — PRODUCTION MODEL TRAINING")
    print("  import antigravity  # Defying the gravity of misinformation! 🚀")
    print("=" * 70)

    # ── Step 1: Load data ──
    print("\n📦 Step 1: Loading dataset...")
    texts, labels = prepare_dataset(dataset_path)

    # ── Step 2: Preprocess text ──
    print("\n🧹 Step 2: Preprocessing text...")
    processor = TextProcessor()
    processed_texts = []
    total = len(texts)
    for i, text in enumerate(texts):
        processed = processor.process(text)
        processed_texts.append(processed)
        if (i + 1) % 2000 == 0 or (i + 1) == total:
            print(f"  Processed {i + 1}/{total} articles...")

    print(f"  ✓ Preprocessed {len(processed_texts)} texts")

    # ── Step 3: TF-IDF Vectorization ──
    print("\n📊 Step 3: TF-IDF Vectorization...")
    vectorizer = TfidfVectorizer(
        max_features=15000,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        sublinear_tf=True
    )

    X = vectorizer.fit_transform(processed_texts)
    y = np.array(labels)

    print(f"  Feature matrix shape: {X.shape}")
    print(f"  Vocabulary size: {len(vectorizer.vocabulary_)}")

    # ── Step 4: Train/Validation/Test Split ──
    # First split: 80% train+val, 20% test
    X_trainval, X_test, y_trainval, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    # Second split: 75% train, 25% val (of trainval) = 60/20/20 overall
    X_train, X_val, y_train, y_val = train_test_split(
        X_trainval, y_trainval, test_size=0.25, random_state=42, stratify=y_trainval
    )
    
    print(f"\n  Split sizes:")
    print(f"    Train set:      {X_train.shape[0]} samples ({X_train.shape[0]/len(y)*100:.0f}%)")
    print(f"    Validation set: {X_val.shape[0]} samples ({X_val.shape[0]/len(y)*100:.0f}%)")
    print(f"    Test set:       {X_test.shape[0]} samples ({X_test.shape[0]/len(y)*100:.0f}%)")

    # ── Step 5: Train and evaluate all models ──
    print("\n" + "=" * 70)
    print("  🤖 TRAINING & EVALUATING MODELS")
    print("=" * 70)
    
    models = get_models()
    all_results = {}
    cv_results = {}

    for name, model in models.items():
        print(f"\n{'─' * 50}")
        print(f"  🤖 Training: {name}")
        print(f"{'─' * 50}")
        
        # Train
        model.fit(X_train, y_train)

        # Cross-validate on train+val combined
        cv_result = cross_validate_model(model, X_trainval, y_trainval, name, cv=5)
        cv_results[name] = cv_result

        # Evaluate on validation set
        val_result = evaluate_model(model, X_val, y_val, name)
        print(f"\n  📋 Validation Results:")
        print(f"     Accuracy:  {val_result['accuracy']:.4f}")
        print(f"     Precision: {val_result['precision']:.4f}")
        print(f"     Recall:    {val_result['recall']:.4f}")
        print(f"     F1 Score:  {val_result['f1_score']:.4f}")
        print(f"     ROC-AUC:   {val_result['roc_auc']:.4f}")

        # Evaluate on test set (final score)
        test_result = evaluate_model(model, X_test, y_test, name)
        print(f"\n  📋 Test Results:")
        print(f"     Accuracy:  {test_result['accuracy']:.4f}")
        print(f"     F1 Score:  {test_result['f1_score']:.4f}")
        print(test_result['classification_report_text'])

        all_results[name] = {
            'model': model,
            'validation': val_result,
            'test': test_result,
            'cross_validation': cv_result,
        }

    # ── Step 6: Select best model (by F1 on test set) ──
    print("\n" + "=" * 70)
    print("  📊 MODEL COMPARISON")
    print("=" * 70)
    
    comparison_rows = []
    for name, result in all_results.items():
        test = result['test']
        cv = result['cross_validation']
        comparison_rows.append({
            'Model': name,
            'Test Accuracy': test['accuracy'],
            'Test F1': test['f1_score'],
            'Test Precision': test['precision'],
            'Test Recall': test['recall'],
            'Test ROC-AUC': test['roc_auc'],
            'CV Accuracy (mean±std)': f"{cv['accuracy']['mean']:.4f}±{cv['accuracy']['std']:.4f}",
        })
        print(f"\n  {name}:")
        print(f"    Test:  Acc={test['accuracy']:.4f}  F1={test['f1_score']:.4f}  AUC={test['roc_auc']:.4f}")
        print(f"    CV:    Acc={cv['accuracy']['mean']:.4f}±{cv['accuracy']['std']:.4f}")
    
    # Select best by F1 score
    best_name = max(all_results, key=lambda n: all_results[n]['test']['f1_score'])
    best_model = all_results[best_name]['model']
    best_test = all_results[best_name]['test']
    
    print(f"\n  🏆 BEST MODEL: {best_name}")
    print(f"     F1 Score:  {best_test['f1_score']:.4f}")
    print(f"     Accuracy:  {best_test['accuracy']:.4f}")
    print(f"     ROC-AUC:   {best_test['roc_auc']:.4f}")

    # ── Step 7: Save everything ──
    print("\n💾 Saving model artifacts...")
    os.makedirs(SAVE_DIR, exist_ok=True)

    model_path = os.path.join(SAVE_DIR, 'fake_news_model.joblib')
    vectorizer_path = os.path.join(SAVE_DIR, 'tfidf_vectorizer.joblib')
    metadata_path = os.path.join(SAVE_DIR, 'model_metadata.joblib')
    report_path = os.path.join(SAVE_DIR, 'training_report.json')
    comparison_path = os.path.join(SAVE_DIR, 'model_comparison.csv')

    joblib.dump(best_model, model_path)
    joblib.dump(vectorizer, vectorizer_path)

    # Save metadata
    metadata = {
        'model_name': best_name,
        'accuracy': best_test['accuracy'],
        'f1_score': best_test['f1_score'],
        'precision': best_test['precision'],
        'recall': best_test['recall'],
        'roc_auc': best_test['roc_auc'],
        'feature_count': X.shape[1],
        'training_samples': X_train.shape[0],
        'validation_samples': X_val.shape[0],
        'test_samples': X_test.shape[0],
        'total_samples': len(y),
        'trained_at': datetime.now().isoformat(),
    }
    joblib.dump(metadata, metadata_path)

    # Save comprehensive training report (JSON)
    training_report = {
        'metadata': metadata,
        'best_model': best_name,
        'comparison': {},
        'dataset_info': {
            'total_samples': len(y),
            'real_count': int(sum(y == 1)),
            'fake_count': int(sum(y == 0)),
            'train_size': X_train.shape[0],
            'val_size': X_val.shape[0],
            'test_size': X_test.shape[0],
            'tfidf_features': X.shape[1],
        },
        'trained_at': datetime.now().isoformat(),
    }
    
    for name, result in all_results.items():
        training_report['comparison'][name] = {
            'test_metrics': {
                k: v for k, v in result['test'].items()
                if k not in ('classification_report_text', 'model_name')
            },
            'cross_validation': result['cross_validation'],
        }
    
    with open(report_path, 'w') as f:
        json.dump(training_report, f, indent=2, default=str)

    # Save comparison table CSV
    comparison_df = pd.DataFrame(comparison_rows)
    comparison_df.to_csv(comparison_path, index=False)
    
    print(f"  ✓ Model saved to: {model_path}")
    print(f"  ✓ Vectorizer saved to: {vectorizer_path}")
    print(f"  ✓ Training report saved to: {report_path}")
    print(f"  ✓ Comparison table saved to: {comparison_path}")
    print(f"\n{'=' * 70}")
    print(f"  ✅ TRAINING COMPLETE!")
    print(f"  🏆 Best: {best_name} (F1={best_test['f1_score']:.4f}, Acc={best_test['accuracy']:.4f})")
    print(f"{'=' * 70}\n")

    return {
        'best_model': best_name,
        'accuracy': best_test['accuracy'],
        'f1_score': best_test['f1_score'],
        'model_path': model_path,
        'vectorizer_path': vectorizer_path,
        'report_path': report_path,
    }


if __name__ == '__main__':
    train_model()
