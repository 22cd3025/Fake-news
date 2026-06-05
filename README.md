# 🔍 Fake News Detection using Real-Time Web Scraping

A production-like system that scrapes 10 news websites in real-time, detects fake news using Machine Learning, and displays results in an interactive Streamlit dashboard.

> Built as a university project demonstrating **Web Scraping**, **Data Engineering**, and **Machine Learning** integration.

---

## 📁 Project Structure

```
project/
│
├── scrapers/                    # Web scraping modules
│   ├── __init__.py
│   ├── config.py                # CSS selectors for 10 news sites
│   ├── base_scraper.py          # Abstract base with rate limiting & retries
│   ├── static_scraper.py        # requests + BeautifulSoup scraper
│   └── dynamic_scraper.py       # Selenium scraper for JS-heavy sites
│
├── model/                       # ML model for fake news detection
│   ├── __init__.py
│   ├── download_dataset.py      # Dataset preparation & synthetic generator
│   ├── train.py                 # Model training (LR + Naive Bayes)
│   ├── predict.py               # Prediction interface
│   └── saved/                   # Saved model artifacts (auto-generated)
│
├── utils/                       # Utility modules
│   ├── __init__.py
│   ├── text_processing.py       # Text cleaning, tokenization, NLP
│   ├── sentiment.py             # Sentiment analysis (TextBlob)
│   ├── deduplication.py         # Duplicate detection (TF-IDF cosine)
│   ├── data_quality.py          # Quality metrics & reporting
│   ├── db.py                    # SQLite database layer
│   └── credibility.py           # Source credibility scoring
│
├── data/                        # Data storage (auto-generated)
│   ├── news.db                  # SQLite database
│   └── fake_news_dataset.csv    # Training dataset
│
├── pipeline.py                  # End-to-end 8-stage pipeline
├── main.py                      # CLI entry point with scheduling
├── app.py                       # Streamlit dashboard
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## 🔄 Pipeline Flowchart

```mermaid
graph TD
    A["🌐 10 News Websites<br/>(Reuters, BBC, CNN, etc.)"] --> B["🕷️ Web Scrapers"]
    
    subgraph Scrapers
        B1["Static Scraper<br/>(requests + BS4)"] 
        B2["Dynamic Scraper<br/>(Selenium)"]
    end
    B --> B1
    B --> B2
    
    B1 --> C["🧹 Text Cleaning<br/>& Preprocessing"]
    B2 --> C
    
    C --> D["🤖 ML Prediction<br/>(Real/Fake)"]
    C --> E["💭 Sentiment Analysis<br/>(Positive/Negative/Neutral)"]
    
    D --> F["💾 SQLite Database"]
    E --> F
    
    F --> G["🔍 Duplicate Detection<br/>(TF-IDF Cosine Similarity)"]
    G --> H["⭐ Credibility Scoring"]
    H --> I["📋 Data Quality Report"]
    
    F --> J["📊 Streamlit Dashboard"]
    I --> J
    
    style A fill:#4facfe,color:#fff
    style D fill:#28a745,color:#fff
    style F fill:#667eea,color:#fff
    style J fill:#f5576c,color:#fff
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd project
pip install -r requirements.txt
```

### 2. Train the Model
```bash
python main.py --train
```
This generates a synthetic dataset and trains Logistic Regression + Naive Bayes classifiers.

### 3. Run the Scraping Pipeline
```bash
# Single run
python main.py --once

# Continuous (every 10 minutes)
python main.py --interval 10
```

### 4. Launch the Dashboard
```bash
streamlit run app.py
```
Open `http://localhost:8501` in your browser.

---

## 🌐 Target News Websites (10 Sources)

| # | Website | Category | Scraper Type |
|---|---------|----------|-------------|
| 1 | Reuters | Global | Static (BS4) |
| 2 | BBC News | Global | Static (BS4) |
| 3 | The Hindu | National | Static (BS4) |
| 4 | NDTV | National | Static (BS4) |
| 5 | Moneycontrol | Finance | Static (BS4) |
| 6 | TechCrunch | Technology | Static (BS4) |
| 7 | ESPN | Sports | Static (BS4) |
| 8 | Times of India | General | Static (BS4) |
| 9 | CNN | Global | Dynamic (Selenium) |
| 10 | Bloomberg | Finance | Dynamic (Selenium) |

---

## 🤖 ML Model Details

### Training Pipeline
1. **Dataset**: Synthetic dataset with 5,000 articles (extendable with Kaggle FakeNews dataset)
2. **Preprocessing**: HTML removal → lowercasing → stopword removal → lemmatization
3. **Vectorization**: TF-IDF (10,000 features, bigrams)
4. **Models Trained**:
   - **Logistic Regression** — fast, interpretable
   - **Multinomial Naive Bayes** — text classification baseline
5. **Best model** saved automatically based on accuracy comparison

### Sample Output
```
FAKE NEWS DETECTION - MODEL TRAINING
=================================================
📦 Loading dataset: 5000 samples
🧹 Preprocessing text...
📊 TF-IDF: 10000 features
🤖 Logistic Regression Accuracy: 0.9840
🤖 Naive Bayes Accuracy:         0.9720
🏆 Best Model: Logistic Regression (0.9840)
💾 Saved to: model/saved/
```

---

## 📊 Dashboard Features

| Feature | Description |
|---------|-------------|
| **News Feed** | Real-time table with prediction labels, confidence, sentiment |
| **Analytics** | Plotly charts — pie charts, histograms, source breakdowns |
| **Credibility** | Source ranking leaderboard with visual bars |
| **Data Quality** | Gauge chart with completeness, accuracy, consistency, freshness |
| **Filters** | Filter by source, prediction (Real/Fake), sentiment |
| **Auto-refresh** | Data refreshes every 60 seconds |

---

## ⚡ Advanced Features

- **🔍 Duplicate Detection**: TF-IDF cosine similarity finds the same story across sources
- **💭 Sentiment Analysis**: TextBlob polarity scoring (positive/negative/neutral)
- **⚠️ Suspicious Keywords**: Flags clickbait phrases ("shocking", "you won't believe", etc.)
- **⭐ Credibility Scoring**: Blends domain reputation + historical fake-rate
- **📋 Data Quality**: Measures completeness, accuracy, consistency, freshness

---

## 🛡️ Scraping Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| **CAPTCHA Protection** | User-agent rotation, rate limiting, request delays |
| **Rate Limiting** | Per-domain delay (2-4s between requests), exponential backoff |
| **Dynamic JS Loading** | Selenium headless Chrome with scroll-based lazy loading |
| **Cloudflare Blocking** | Rotating user-agents via `fake-useragent`, realistic headers |
| **Login-based Access** | Skip paywalled content, use public-facing pages only |
| **Anti-bot Detection** | Random delays, `--disable-blink-features=AutomationControlled` |
| **Page Structure Changes** | CSS selectors in centralized `config.py`, easy to update |

---

## 📈 Data Quality Metrics

The system evaluates four quality dimensions:

| Metric | Weight | What it Measures |
|--------|--------|-----------------|
| **Completeness** | 30% | Are all fields (title, text, source, URL) filled? |
| **Accuracy** | 30% | Are URLs valid? Is text long enough? Titles meaningful? |
| **Consistency** | 25% | No duplicate URLs? Valid prediction labels? Confidence 0-1? |
| **Freshness** | 15% | How recent are the scraped articles? |

**Grading Scale**: A (90+), B (75-89), C (60-74), D (40-59), F (<40)

---

## 🎓 Learning Outcomes

1. **Web Scraping**: Static (BeautifulSoup) and dynamic (Selenium) scraping techniques
2. **Data Engineering**: Building end-to-end data pipelines with scheduling
3. **NLP/ML**: Text preprocessing, TF-IDF vectorization, classification models
4. **Data Quality**: Evaluating completeness, accuracy, consistency, freshness
5. **Databases**: SQLite for persistent structured storage
6. **Visualization**: Streamlit + Plotly for interactive dashboards
7. **Software Engineering**: Modular architecture, OOP design, error handling
8. **Anti-blocking**: Rate limiting, user-agent rotation, retry strategies

---

## 🛠️ CLI Commands Reference

```bash
python main.py --train             # Train the ML model
python main.py --once              # Run one scrape cycle
python main.py --interval 15       # Scrape every 15 minutes
python main.py --export            # Export DB to CSV
streamlit run app.py               # Launch dashboard
```

---

## 📝 License

This project is built for educational/university purposes.

```python
import antigravity  # Because this project defies the gravity of fake news! 🚀
```
