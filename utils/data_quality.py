"""
Data Quality Evaluation Module for Fake News Detection.
Measures completeness, accuracy, consistency, and freshness of scraped data.
"""

from datetime import datetime, timedelta
import pandas as pd


class DataQualityEvaluator:
    """
    Evaluates data quality across four dimensions:
    - Completeness: Are all required fields present?
    - Accuracy: Are values in expected formats?
    - Consistency: Are there conflicting or inconsistent entries?
    - Freshness: How recent is the data?
    
    Usage:
        evaluator = DataQualityEvaluator()
        report = evaluator.evaluate(articles_df)
    """

    REQUIRED_FIELDS = ['title', 'text', 'source', 'url', 'scraped_at']
    OPTIONAL_FIELDS = ['author', 'date', 'prediction', 'confidence']

    def measure_completeness(self, df: pd.DataFrame) -> dict:
        """
        Measure what percentage of fields are filled (non-null, non-empty).
        
        Returns:
            dict with per-field and overall completeness percentages
        """
        if df.empty:
            return {'overall': 0.0, 'per_field': {}}

        per_field = {}
        all_fields = self.REQUIRED_FIELDS + self.OPTIONAL_FIELDS

        for field in all_fields:
            if field in df.columns:
                non_null = df[field].notna().sum()
                non_empty = df[field].apply(
                    lambda x: bool(str(x).strip()) if pd.notna(x) else False
                ).sum()
                per_field[field] = round(non_empty / len(df) * 100, 2)
            else:
                per_field[field] = 0.0

        overall = round(sum(per_field.values()) / len(per_field), 2) if per_field else 0.0
        return {'overall': overall, 'per_field': per_field}

    def measure_accuracy(self, df: pd.DataFrame) -> dict:
        """
        Check if values are in expected formats.
        - URLs should start with http
        - Dates should be parseable
        - Text should have minimum length
        """
        if df.empty:
            return {'overall': 0.0, 'details': {}}

        checks = {}
        total_checks = 0
        passed_checks = 0

        # URL format check
        if 'url' in df.columns:
            valid_urls = df['url'].apply(
                lambda x: str(x).startswith(('http://', 'https://')) if pd.notna(x) else False
            ).sum()
            checks['valid_urls'] = round(valid_urls / len(df) * 100, 2)
            total_checks += len(df)
            passed_checks += valid_urls

        # Text length check (minimum 50 characters for meaningful content)
        if 'text' in df.columns:
            valid_text = df['text'].apply(
                lambda x: len(str(x)) >= 50 if pd.notna(x) else False
            ).sum()
            checks['valid_text_length'] = round(valid_text / len(df) * 100, 2)
            total_checks += len(df)
            passed_checks += valid_text

        # Title not empty
        if 'title' in df.columns:
            valid_titles = df['title'].apply(
                lambda x: len(str(x).strip()) > 5 if pd.notna(x) else False
            ).sum()
            checks['valid_titles'] = round(valid_titles / len(df) * 100, 2)
            total_checks += len(df)
            passed_checks += valid_titles

        overall = round(passed_checks / total_checks * 100, 2) if total_checks > 0 else 0.0
        return {'overall': overall, 'details': checks}

    def measure_consistency(self, df: pd.DataFrame) -> dict:
        """
        Check data consistency:
        - No duplicate URLs
        - Source names are standardized
        - Predictions are valid labels
        """
        if df.empty:
            return {'overall': 0.0, 'details': {}}

        checks = {}

        # Duplicate URL check
        if 'url' in df.columns:
            total = len(df)
            unique = df['url'].nunique()
            checks['unique_urls_pct'] = round(unique / total * 100, 2) if total > 0 else 0.0

        # Prediction label validity
        if 'prediction' in df.columns:
            valid_labels = df['prediction'].apply(
                lambda x: str(x).upper() in ['REAL', 'FAKE', 'UNKNOWN', ''] if pd.notna(x) else True
            ).sum()
            checks['valid_predictions'] = round(valid_labels / len(df) * 100, 2)

        # Confidence range check (should be 0-1)
        if 'confidence' in df.columns:
            valid_conf = df['confidence'].apply(
                lambda x: 0 <= float(x) <= 1 if pd.notna(x) else True
            ).sum()
            checks['valid_confidence'] = round(valid_conf / len(df) * 100, 2)

        overall = round(sum(checks.values()) / len(checks), 2) if checks else 0.0
        return {'overall': overall, 'details': checks}

    def measure_freshness(self, df: pd.DataFrame, max_age_hours: int = 24) -> dict:
        """
        Measure how fresh/recent the data is.
        
        Args:
            df: DataFrame with 'scraped_at' column
            max_age_hours: Maximum acceptable age in hours
        """
        if df.empty or 'scraped_at' not in df.columns:
            return {'overall': 0.0, 'details': {}}

        now = datetime.now()
        cutoff = now - timedelta(hours=max_age_hours)

        try:
            scraped_times = pd.to_datetime(df['scraped_at'], errors='coerce')
            fresh_count = (scraped_times >= cutoff).sum()
            freshness_pct = round(fresh_count / len(df) * 100, 2)

            oldest = scraped_times.min()
            newest = scraped_times.max()
            avg_age_hours = round(
                (now - scraped_times.mean()).total_seconds() / 3600, 2
            ) if scraped_times.notna().any() else None

        except Exception:
            freshness_pct = 0.0
            oldest = newest = avg_age_hours = None

        return {
            'overall': freshness_pct,
            'details': {
                'fresh_articles_pct': freshness_pct,
                'oldest_article': str(oldest) if oldest else 'N/A',
                'newest_article': str(newest) if newest else 'N/A',
                'avg_age_hours': avg_age_hours
            }
        }

    def evaluate(self, df: pd.DataFrame) -> dict:
        """
        Run all quality evaluations and return a comprehensive report.
        
        Returns:
            dict with completeness, accuracy, consistency, freshness scores
            and an overall quality score.
        """
        if df.empty:
            return {
                'total_records': 0,
                'overall_score': 0.0,
                'completeness': {'overall': 0.0, 'per_field': {}},
                'accuracy': {'overall': 0.0, 'details': {}},
                'consistency': {'overall': 0.0, 'details': {}},
                'freshness': {'overall': 0.0, 'details': {}},
                'grade': 'F'
            }

        completeness = self.measure_completeness(df)
        accuracy = self.measure_accuracy(df)
        consistency = self.measure_consistency(df)
        freshness = self.measure_freshness(df)

        # Weighted overall score
        overall = round(
            completeness['overall'] * 0.30 +
            accuracy['overall'] * 0.30 +
            consistency['overall'] * 0.25 +
            freshness['overall'] * 0.15,
            2
        )

        # Letter grade
        if overall >= 90:
            grade = 'A'
        elif overall >= 75:
            grade = 'B'
        elif overall >= 60:
            grade = 'C'
        elif overall >= 40:
            grade = 'D'
        else:
            grade = 'F'

        return {
            'total_records': len(df),
            'overall_score': overall,
            'completeness': completeness,
            'accuracy': accuracy,
            'consistency': consistency,
            'freshness': freshness,
            'grade': grade
        }
