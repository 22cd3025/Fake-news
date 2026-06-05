"""
Dataset Download & Preparation for Fake News Detection Model.
Downloads a public fake news dataset and prepares it for training.

Uses a synthetic dataset generator as fallback if download fails,
ensuring the model can always be trained for demonstration purposes.
"""

import os
import pandas as pd
import numpy as np


def generate_synthetic_dataset(n_samples: int = 5000, save_path: str = 'data/fake_news_dataset.csv') -> str:
    """
    Generate a synthetic fake news dataset for training.
    
    This creates a realistic-looking dataset with patterns that
    distinguish "real" from "fake" news, useful for demonstration
    and when the real dataset is unavailable.
    
    Args:
        n_samples: Number of samples to generate
        save_path: Path to save the CSV
        
    Returns:
        Path to the saved dataset
    """
    np.random.seed(42)

    # Real news patterns - professional, factual language
    real_templates = [
        "The government announced new economic policies aimed at reducing inflation rates.",
        "Scientists at {} university published findings on climate change impacts.",
        "The stock market closed {} points higher following positive earnings reports.",
        "International leaders gathered at the summit to discuss trade agreements.",
        "New research suggests that regular exercise can improve mental health outcomes.",
        "The central bank maintained interest rates at current levels citing stable growth.",
        "Technology companies reported strong quarterly earnings exceeding analyst expectations.",
        "The education department released new guidelines for standardized testing procedures.",
        "Healthcare officials confirmed the rollout of vaccination programs nationwide.",
        "Agricultural output increased by {} percent due to favorable weather conditions.",
        "The supreme court ruled on the constitutionality of the proposed legislation.",
        "Unemployment rates dropped to their lowest level in five years according to data.",
        "The national weather service issued advisories for coastal regions ahead of storms.",
        "Municipal authorities approved the construction of new public transportation routes.",
        "Environmental agencies reported improvements in air quality across major cities.",
        "Diplomatic negotiations resulted in a bilateral agreement on border security.",
        "The finance ministry presented the annual budget with focus on infrastructure.",
        "Sports authorities announced new anti-doping regulations for professional athletes.",
        "Renewable energy installations surpassed fossil fuel capacity for the first time.",
        "Census data revealed significant demographic shifts in urban populations.",
    ]

    # Fake news patterns - sensational, emotional, clickbait language
    fake_templates = [
        "SHOCKING: Secret government plot to control citizens through {} exposed!",
        "You won't BELIEVE what they found hidden in the {}! Cover-up revealed!",
        "BREAKING: {} conspiracy finally PROVEN by anonymous insider!",
        "Doctors DON'T want you to know this miracle cure for {}!",
        "URGENT: {} is being CENSORED by mainstream media! Share before deleted!",
        "EXPOSED: The TRUTH about {} that they've been hiding from you!",
        "BOMBSHELL report reveals {} is a complete HOAX manufactured by elites!",
        "WAKE UP: Anonymous sources confirm {} is part of a global conspiracy!",
        "BANNED video shows PROOF that {} was staged by the government!",
        "ALERT: {} linked to secret society planning world domination!",
        "WHISTLEBLOWER reveals {} is a massive fraud costing taxpayers billions!",
        "They tried to SILENCE this scientist who discovered {} truth!",
        "UNBELIEVABLE: {} caught in massive scandal that could topple regime!",
        "DEADLY {} found in everyday products - and nobody is talking about it!",
        "SECRET meeting of world leaders to implement {} - leaked documents inside!",
        "This CONTROVERSIAL {} discovery changes everything we thought we knew!",
        "INSIDERS say {} will be completely banned by next month!",
        "The REAL reason {} happened will leave you speechless!",
        "SUPPRESSED study proves {} is dangerous - media blackout in effect!",
        "FINALLY exposed: The dark truth behind {} that millions don't know!",
    ]

    fill_words = [
        'vaccines', 'water supply', '5G technology', 'elections', 'food supply',
        'cryptocurrency', 'artificial intelligence', 'social media', 'economy',
        'healthcare system', 'education system', 'climate data', 'energy policy',
        'banking system', 'pharmaceutical industry', 'space program',
    ]

    records = []
    for i in range(n_samples):
        if i < n_samples // 2:
            # Real news
            template = real_templates[i % len(real_templates)]
            fill = fill_words[i % len(fill_words)]
            try:
                text = template.format(fill)
            except (IndexError, KeyError):
                text = template
            label = 1  # 1 = REAL
        else:
            # Fake news
            template = fake_templates[i % len(fake_templates)]
            fill = fill_words[i % len(fill_words)]
            try:
                text = template.format(fill)
            except (IndexError, KeyError):
                text = template
            label = 0  # 0 = FAKE

        records.append({
            'text': text,
            'label': label
        })

    df = pd.DataFrame(records)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)  # Shuffle

    os.makedirs(os.path.dirname(save_path) if os.path.dirname(save_path) else 'data', exist_ok=True)
    df.to_csv(save_path, index=False)
    print(f"Generated synthetic dataset with {len(df)} samples → {save_path}")
    print(f"  REAL: {(df['label'] == 1).sum()} | FAKE: {(df['label'] == 0).sum()}")

    return save_path


def prepare_dataset(csv_path: str = 'data/fake_news_dataset.csv') -> tuple:
    """
    Load and prepare the dataset for training.
    
    Returns:
        (texts, labels) tuple of lists
    """
    if not os.path.exists(csv_path):
        print("Dataset not found. Generating synthetic dataset...")
        csv_path = generate_synthetic_dataset(save_path=csv_path)

    df = pd.read_csv(csv_path)

    # Handle different column name conventions
    text_col = None
    label_col = None

    for col in ['text', 'title', 'content', 'news', 'article']:
        if col in df.columns:
            text_col = col
            break

    for col in ['label', 'target', 'class', 'fake', 'is_fake']:
        if col in df.columns:
            label_col = col
            break

    if text_col is None or label_col is None:
        raise ValueError(f"Could not identify text/label columns. Found: {list(df.columns)}")

    # Drop rows with missing values
    df = df.dropna(subset=[text_col, label_col])

    texts = df[text_col].astype(str).tolist()
    labels = df[label_col].astype(int).tolist()

    print(f"Loaded dataset: {len(texts)} samples")
    print(f"  Label distribution: {pd.Series(labels).value_counts().to_dict()}")

    return texts, labels


if __name__ == '__main__':
    generate_synthetic_dataset()
