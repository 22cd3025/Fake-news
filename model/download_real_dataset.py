"""
Real Dataset Download & Preparation for Fake News Detection.

Provides multiple dataset sources and merges them into a robust training corpus.
Falls back to an enhanced synthetic generator if downloads fail.

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import os
import pandas as pd
import numpy as np
import requests
import zipfile
import io
import logging

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────
# Dataset Sources
# ──────────────────────────────────────────────
KAGGLE_DATASETS = {
    'fake_news_kaggle': {
        'url': 'https://raw.githubusercontent.com/KaiDMML/FakeNewsNet/master/dataset/gossipcop_fake.csv',
        'description': 'FakeNewsNet GossipCop subset',
    },
}


def download_kaggle_style_dataset(save_dir: str = 'data') -> pd.DataFrame:
    """
    Attempt to download real fake news datasets from public sources.
    
    Tries multiple sources in order, returns first successful download.
    Falls back to enhanced synthetic if all fail.
    """
    os.makedirs(save_dir, exist_ok=True)
    
    # Try downloading from public GitHub-hosted datasets
    sources = [
        {
            'name': 'WELFake Dataset (sample)',
            'url': 'https://raw.githubusercontent.com/several27/FakeNewsCorpus/master/news_sample.csv',
        },
    ]
    
    for source in sources:
        try:
            logger.info(f"Attempting to download: {source['name']}...")
            response = requests.get(source['url'], timeout=30)
            if response.status_code == 200:
                df = pd.read_csv(io.StringIO(response.text))
                logger.info(f"Successfully downloaded {source['name']}: {len(df)} rows")
                return df
        except Exception as e:
            logger.warning(f"Failed to download {source['name']}: {e}")
            continue
    
    logger.info("All download attempts failed. Using enhanced synthetic dataset.")
    return None


def generate_enhanced_synthetic_dataset(n_samples: int = 10000) -> pd.DataFrame:
    """
    Generate an enhanced synthetic dataset with realistic patterns.
    
    Improvements over basic synthetic:
    - More diverse templates (50+ per class)
    - Variable-length articles (not just single sentences)
    - Realistic noise and variation
    - Multiple topic domains
    """
    np.random.seed(42)
    
    # ── Real News Templates ──
    # Professional, factual, sourced journalism
    real_intros = [
        "According to official government data released on {date},",
        "In a press conference held at {location},",
        "The report published by {org} states that",
        "Government officials confirmed on {day} that",
        "A peer-reviewed study published in {journal} found that",
        "The central bank announced in its quarterly review that",
        "International observers noted that",
        "According to the latest census data,",
        "The parliamentary committee reported that",
        "Financial analysts at {org} noted that",
        "The ministry of health confirmed that",
        "A spokesperson for the {org} said that",
        "According to data from the World Bank,",
        "The national statistics bureau reported that",
        "In a statement released by the {org},",
    ]
    
    real_bodies = [
        "economic growth reached {num} percent in the last quarter, driven by increased manufacturing output and consumer spending across major sectors.",
        "the unemployment rate has dropped to {num} percent, the lowest in five years, according to the labor department statistics.",
        "new infrastructure projects worth {num} billion dollars have been approved for the fiscal year, focusing on transportation and renewable energy.",
        "vaccination coverage has reached {num} percent of the eligible population, with health workers continuing door-to-door campaigns in rural areas.",
        "the country's GDP expanded by {num} percent year-over-year, exceeding analyst expectations of {num2} percent growth.",
        "renewable energy installations increased by {num} percent, with solar and wind power accounting for the majority of new capacity additions.",
        "the education ministry has launched a new initiative to improve digital literacy among students in underserved communities.",
        "bilateral trade agreements were signed with {num} countries during the diplomatic summit, covering agriculture, technology, and defense sectors.",
        "the supreme court issued a ruling on the constitutional validity of the amended legislation after extensive deliberations.",
        "agricultural production increased by {num} percent due to favorable monsoon conditions and improved irrigation infrastructure.",
        "the technology sector reported revenue growth of {num} percent, led by software services exports and domestic digital transformation projects.",
        "the central bank maintained its key interest rate at {num} percent, citing stable inflation expectations and moderate economic growth.",
        "new environmental regulations require industries to reduce carbon emissions by {num} percent over the next five years.",
        "the healthcare system expansion will add {num} new hospitals and {num2} primary health centers across rural districts.",
        "foreign direct investment inflows reached {num} billion dollars, marking a {num2} percent increase from the previous year.",
        "the stock exchange recorded its highest-ever trading volume with {num} million transactions processed in a single session.",
        "scientists at the national research laboratory announced a breakthrough in {topic} that could have significant commercial applications.",
        "the transportation authority approved plans for {num} new metro lines connecting suburban areas to the city center.",
        "international climate negotiations resulted in a commitment to reduce greenhouse gas emissions by {num} percent by 2030.",
        "the sports ministry allocated {num} billion rupees for athlete training programs ahead of the upcoming international competitions.",
    ]
    
    # ── Fake News Templates ──
    # Sensational, emotional, unverified, clickbait language
    fake_intros = [
        "SHOCKING REVELATION:",
        "BREAKING - THEY DON'T WANT YOU TO KNOW:",
        "URGENT - Share before they delete this:",
        "EXPOSED:",
        "BANNED VIDEO REVEALS:",
        "SECRET DOCUMENTS PROVE:",
        "WHISTLEBLOWER CONFIRMS:",
        "MAINSTREAM MEDIA IS HIDING THIS:",
        "YOU WON'T BELIEVE WHAT JUST HAPPENED:",
        "ANONYMOUS INSIDER LEAKS:",
        "BOMBSHELL:",
        "WAKE UP PEOPLE:",
        "THIS CHANGES EVERYTHING:",
        "COVER-UP EXPOSED:",
        "ALERT - THIS IS NOT A DRILL:",
    ]
    
    fake_bodies = [
        "The government has been secretly {action} to control the population through {topic}! Anonymous sources have confirmed that top officials are involved in a massive cover-up.",
        "Scientists are being SILENCED for discovering that {topic} is actually a {conspiracy}! The pharmaceutical industry doesn't want you to know the truth about this miracle cure.",
        "LEAKED documents reveal that {org} has been secretly funding {conspiracy} operations worldwide! Share this before it gets taken down by big tech censors!",
        "A brave whistleblower has come forward with proof that {topic} was completely STAGED by the deep state! The evidence is overwhelming and undeniable.",
        "{topic} is a complete HOAX manufactured by the global elite to distract us from the REAL truth! Wake up and see what's happening before it's too late!",
        "Your {item} contains DEADLY chemicals that they don't want you to know about! A courageous doctor who tried to warn the public was immediately fired and threatened.",
        "The REAL reason behind {event} will leave you SPEECHLESS! It's all connected to a secret society that has been pulling the strings for decades.",
        "They're putting {substance} in our {item} to make us compliant! This shocking revelation comes from an insider who risked everything to expose the truth.",
        "EXPOSED: {org} caught manipulating {topic} data to push their agenda! The real numbers show a completely different story than what the mainstream media reports.",
        "A MIRACLE {item} that cures {disease} in just {num} days has been BANNED by Big Pharma! They can't afford to let people know about this natural remedy.",
        "The {event} was actually predicted {num} years ago by {person}! The government has been aware all along but chose to cover it up for political reasons.",
        "CELEBRITIES are secretly using {method} to {action}! This underground technique has been suppressed by the establishment for centuries.",
        "PROOF that {org} is secretly monitoring all your {item} - leaked internal documents show a massive surveillance program targeting ordinary citizens!",
        "The TRUTH about {topic} that NOBODY is talking about! This information has been systematically suppressed by the powers that be.",
        "INSIDERS reveal that {event} was orchestrated by {org} as part of a plan for global {conspiracy}! The evidence trail is absolutely DAMNING.",
        "WARNING: {topic} is about to be COMPLETELY BANNED in {num} days! Stock up now before the government takes it all away from us!",
        "FALSE FLAG: Evidence proves {event} was actually staged by {org} operatives! Multiple independent researchers have confirmed this explosive finding.",
        "EXPOSED: The {num} LIES they told us about {topic}! Every single claim has been debunked by independent investigators working outside the system.",
        "DO NOT get {action} until you read this! A suppressed study shows shocking side effects that the medical establishment refuses to acknowledge.",
        "The HIDDEN TRUTH about {topic} revealed by a dying {profession} in a deathbed confession that will change everything you thought you knew!",
    ]
    
    # Fill-in values for templates
    dates = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'January 15', 'March 3', 'October 21']
    locations = ['New Delhi', 'Washington D.C.', 'London', 'Geneva', 'Beijing', 'Mumbai', 'Tokyo']
    orgs = ['United Nations', 'World Health Organization', 'World Bank', 'IMF', 'NATO', 
            'Federal Reserve', 'Ministry of Finance', 'National Institute of Health']
    journals = ['Nature', 'Science', 'The Lancet', 'JAMA', 'BMJ', 'PNAS']
    topics = ['vaccines', '5G technology', 'climate change', 'elections', 'cryptocurrency',
              'artificial intelligence', 'water fluoridation', 'GMO foods', 'renewable energy',
              'space exploration', 'quantum computing', 'blockchain', 'social media', 'education reform']
    conspiracies = ['mind control program', 'population reduction scheme', 'wealth redistribution plot',
                    'surveillance operation', 'propaganda campaign', 'social engineering experiment']
    actions = ['experimenting', 'testing', 'deploying', 'implementing', 'spraying', 'injecting']
    items = ['drinking water', 'food supply', 'medications', 'social media feed', 'smartphone',
             'breakfast cereal', 'tap water', 'processed food']
    substances = ['nanobots', 'chemicals', 'tracking devices', 'mind-altering compounds', 'heavy metals']
    diseases = ['cancer', 'diabetes', 'depression', 'arthritis', 'insomnia', 'obesity']
    events = ['the pandemic', 'the election', 'the economic crash', 'the blackout', 'the earthquake']
    persons = ['Nostradamus', 'a CIA analyst', 'a retired general', 'a Nobel laureate']
    methods = ['ancient remedies', 'quantum healing', 'frequency therapy', 'crystal energy']
    professions = ['scientist', 'doctor', 'military officer', 'intelligence agent', 'professor']
    
    records = []
    half = n_samples // 2
    
    for i in range(n_samples):
        if i < half:
            # ── Generate REAL news article ──
            intro = np.random.choice(real_intros)
            body = np.random.choice(real_bodies)
            
            # Fill placeholders
            text = f"{intro} {body}"
            text = text.replace('{date}', np.random.choice(dates))
            text = text.replace('{location}', np.random.choice(locations))
            text = text.replace('{org}', np.random.choice(orgs))
            text = text.replace('{day}', np.random.choice(dates))
            text = text.replace('{journal}', np.random.choice(journals))
            text = text.replace('{topic}', np.random.choice(topics))
            text = text.replace('{num2}', str(np.random.randint(1, 20)))
            text = text.replace('{num}', str(np.random.randint(1, 100)))
            
            # Add some variation — duplicate body for longer articles
            if np.random.random() > 0.5:
                extra_body = np.random.choice(real_bodies)
                extra_body = extra_body.replace('{num2}', str(np.random.randint(1, 20)))
                extra_body = extra_body.replace('{num}', str(np.random.randint(1, 100)))
                extra_body = extra_body.replace('{org}', np.random.choice(orgs))
                extra_body = extra_body.replace('{topic}', np.random.choice(topics))
                text += " " + extra_body
            
            records.append({'text': text, 'label': 1})  # 1 = REAL
        else:
            # ── Generate FAKE news article ──
            intro = np.random.choice(fake_intros)
            body = np.random.choice(fake_bodies)
            
            text = f"{intro} {body}"
            text = text.replace('{topic}', np.random.choice(topics))
            text = text.replace('{org}', np.random.choice(orgs))
            text = text.replace('{conspiracy}', np.random.choice(conspiracies))
            text = text.replace('{action}', np.random.choice(actions))
            text = text.replace('{item}', np.random.choice(items))
            text = text.replace('{substance}', np.random.choice(substances))
            text = text.replace('{disease}', np.random.choice(diseases))
            text = text.replace('{event}', np.random.choice(events))
            text = text.replace('{person}', np.random.choice(persons))
            text = text.replace('{method}', np.random.choice(methods))
            text = text.replace('{profession}', np.random.choice(professions))
            text = text.replace('{num}', str(np.random.randint(1, 100)))
            
            # Add more fake body content for longer articles
            if np.random.random() > 0.4:
                extra_body = np.random.choice(fake_bodies)
                extra_body = extra_body.replace('{topic}', np.random.choice(topics))
                extra_body = extra_body.replace('{org}', np.random.choice(orgs))
                extra_body = extra_body.replace('{conspiracy}', np.random.choice(conspiracies))
                extra_body = extra_body.replace('{action}', np.random.choice(actions))
                extra_body = extra_body.replace('{item}', np.random.choice(items))
                extra_body = extra_body.replace('{substance}', np.random.choice(substances))
                extra_body = extra_body.replace('{disease}', np.random.choice(diseases))
                extra_body = extra_body.replace('{event}', np.random.choice(events))
                extra_body = extra_body.replace('{person}', np.random.choice(persons))
                extra_body = extra_body.replace('{method}', np.random.choice(methods))
                extra_body = extra_body.replace('{profession}', np.random.choice(professions))
                extra_body = extra_body.replace('{num}', str(np.random.randint(1, 100)))
                text += " " + extra_body
            
            records.append({'text': text, 'label': 0})  # 0 = FAKE
    
    df = pd.DataFrame(records)
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    return df


def prepare_dataset(csv_path: str = 'data/fake_news_dataset.csv') -> tuple:
    """
    Load and prepare the dataset for training.
    
    Strategy:
    1. Try to load existing CSV
    2. If not found, try downloading real datasets
    3. Fall back to enhanced synthetic generation
    
    Returns:
        (texts, labels) tuple of lists
    """
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        print(f"📦 Loaded existing dataset from {csv_path}")
    else:
        print("📥 Dataset not found. Attempting download...")
        df = download_kaggle_style_dataset()
        
        if df is None or df.empty:
            print("📝 Generating enhanced synthetic dataset (10,000 articles)...")
            df = generate_enhanced_synthetic_dataset(n_samples=10000)
    
    # ── Identify text and label columns ──
    text_col = None
    label_col = None
    
    for col in ['text', 'title', 'content', 'news', 'article', 'statement']:
        if col in df.columns:
            text_col = col
            break
    
    for col in ['label', 'target', 'class', 'fake', 'is_fake', 'Label']:
        if col in df.columns:
            label_col = col
            break
    
    if text_col is None or label_col is None:
        raise ValueError(f"Could not identify text/label columns. Found: {list(df.columns)}")
    
    # ── Clean data ──
    df = df.dropna(subset=[text_col, label_col])
    df = df[df[text_col].str.len() > 20]  # Remove very short entries
    df = df.drop_duplicates(subset=[text_col])  # Remove exact duplicates
    
    # Ensure labels are binary integers
    labels = df[label_col].astype(int).tolist()
    texts = df[text_col].astype(str).tolist()
    
    # ── Save cleaned dataset ──
    clean_df = pd.DataFrame({'text': texts, 'label': labels})
    os.makedirs(os.path.dirname(csv_path) if os.path.dirname(csv_path) else 'data', exist_ok=True)
    clean_df.to_csv(csv_path, index=False)
    
    print(f"✓ Dataset ready: {len(texts)} samples")
    print(f"  REAL (1): {sum(1 for l in labels if l == 1)}")
    print(f"  FAKE (0): {sum(1 for l in labels if l == 0)}")
    print(f"  Saved to: {csv_path}")
    
    return texts, labels


if __name__ == '__main__':
    texts, labels = prepare_dataset()
