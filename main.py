"""
Main Entry Point for Fake News Detection System — Production Grade.

Runs the pipeline with scheduling, model training, evaluation, and testing.

Usage:
    # Train the model (multi-model comparison):
    python main.py --train

    # Evaluate the trained model:
    python main.py --evaluate

    # Run single scrape cycle:
    python main.py --once

    # Run continuously (every 10 minutes):
    python main.py --interval 10

    # Run unit tests:
    python main.py --test

    # Export results to CSV:
    python main.py --export

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import argparse
import time
import sys
import schedule

from pipeline import FakeNewsPipeline
from model.train import train_model
from utils.db import NewsDatabase


def run_once():
    """Execute a single pipeline run."""
    pipeline = FakeNewsPipeline()
    try:
        result = pipeline.run()
        return result
    finally:
        pipeline.cleanup()


def run_scheduled(interval_minutes: int = 10):
    """
    Run the pipeline on a schedule.
    
    Args:
        interval_minutes: Minutes between each pipeline run
    """
    print(f"\n📡 Fake News Detection Pipeline")
    print(f"   Running every {interval_minutes} minutes")
    print(f"   Press Ctrl+C to stop\n")

    def job():
        print(f"\n⏰ Scheduled run at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        try:
            pipeline = FakeNewsPipeline()
            pipeline.run()
            pipeline.cleanup()
        except Exception as e:
            print(f"❌ Pipeline error: {e}")

    # Run once immediately
    job()

    # Schedule future runs
    schedule.every(interval_minutes).minutes.do(job)

    try:
        while True:
            schedule.run_pending()
            time.sleep(30)  # Check every 30 seconds
    except KeyboardInterrupt:
        print("\n\n👋 Pipeline stopped by user")


def export_data(filepath: str = 'data/news_export.csv'):
    """Export all stored articles to CSV."""
    db = NewsDatabase()
    path = db.export_to_csv(filepath)
    print(f"✓ Data exported to: {path}")


def run_tests():
    """Run the pytest test suite."""
    import subprocess
    print("\n🧪 Running unit tests...\n")
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=short'],
        cwd='.'
    )
    return result.returncode


def evaluate_model_cmd():
    """Run model evaluation and print results."""
    try:
        from model.evaluate import (
            load_training_report, get_feature_importance,
            get_all_model_metrics
        )
    except ImportError:
        print("❌ Evaluation module not found.")
        return

    report = load_training_report()
    if not report:
        print("❌ No training report found. Train the model first: python main.py --train")
        return

    print("\n" + "=" * 60)
    print("  📊 MODEL EVALUATION REPORT")
    print("=" * 60)
    print(f"\n  🏆 Best Model: {report.get('best_model', 'N/A')}")
    print(f"  📅 Trained at: {report.get('trained_at', 'N/A')}")

    metrics = get_all_model_metrics()
    if metrics:
        print(f"\n  {'Model':<25} {'Accuracy':>10} {'F1':>10} {'AUC':>10}")
        print(f"  {'─' * 55}")
        for m in metrics:
            best = " 🏆" if m['is_best'] else ""
            print(f"  {m['model_name']:<25} {m['test_accuracy']:>10.4f} {m['test_f1']:>10.4f} {m['test_roc_auc']:>10.4f}{best}")

    features = get_feature_importance(top_n=10)
    if features['fake_indicators']:
        print(f"\n  Top FAKE indicators:")
        for word, score in features['fake_indicators'][:10]:
            print(f"    {word:25s} → {score:+.4f}")
    if features['real_indicators']:
        print(f"\n  Top REAL indicators:")
        for word, score in features['real_indicators'][:10]:
            print(f"    {word:25s} → {score:+.4f}")


def main():
    parser = argparse.ArgumentParser(
        description='🔍 Fake News Detection System — Production Grade',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --train           Train the ML model (4 models compared)
  python main.py --evaluate        Show model evaluation report
  python main.py --once            Run one scrape cycle
  python main.py --interval 15     Scrape every 15 minutes
  python main.py --test            Run unit tests
  python main.py --export          Export results to CSV
  streamlit run app.py             Launch the dashboard
        """
    )

    parser.add_argument(
        '--once', action='store_true',
        help='Run a single pipeline cycle'
    )
    parser.add_argument(
        '--interval', type=int, default=0,
        help='Run pipeline every N minutes (continuous mode)'
    )
    parser.add_argument(
        '--train', action='store_true',
        help='Train the fake news detection model'
    )
    parser.add_argument(
        '--evaluate', action='store_true',
        help='Show model evaluation report'
    )
    parser.add_argument(
        '--test', action='store_true',
        help='Run unit tests with pytest'
    )
    parser.add_argument(
        '--export', action='store_true',
        help='Export stored articles to CSV'
    )
    parser.add_argument(
        '--export-path', type=str, default='data/news_export.csv',
        help='CSV export file path (default: data/news_export.csv)'
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("  🔍 FAKE NEWS DETECTION SYSTEM — PRODUCTION GRADE")
    print("  Real-Time Web Scraping + ML Prediction Pipeline")
    print("  import antigravity  # Defying misinformation! 🚀")
    print("=" * 60)

    if args.train:
        print("\n📚 Training fake news detection model...\n")
        train_model()

    elif args.evaluate:
        evaluate_model_cmd()

    elif args.test:
        exit_code = run_tests()
        sys.exit(exit_code)

    elif args.export:
        print("\n📁 Exporting data...\n")
        export_data(args.export_path)

    elif args.once:
        print("\n▶️  Running single pipeline cycle...\n")
        result = run_once()
        print(f"\n✓ Pipeline result: {result}")

    elif args.interval > 0:
        run_scheduled(args.interval)

    else:
        # Default: train model if needed, then run once
        from model.predict import FakeNewsPredictor
        predictor = FakeNewsPredictor()
        if not predictor.is_model_loaded():
            print("\n📚 No trained model found. Training first...\n")
            train_model()

        print("\n▶️  Running pipeline...\n")
        result = run_once()
        print(f"\n✓ Complete! Launch dashboard with: streamlit run app.py")


if __name__ == '__main__':
    main()
