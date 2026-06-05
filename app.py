"""
Streamlit Dashboard for Fake News Detection System — Production Grade.

7 Pages:
1. 📰 News Feed — Real-time article table with filters
2. 📊 Analytics — Charts, distributions, time-based trends
3. 🔬 Live Analyzer — Paste text/URL → instant verdict + explanation
4. 🧠 Model Insights — Training metrics, confusion matrix, feature importance
5. 📜 Pipeline History — Run timeline, stage performance
6. 🏆 Source Credibility — Credibility leaderboard
7. 📋 Data Quality — Quality metrics and grade

Launch with:
    streamlit run app.py

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime
import json
import requests
from bs4 import BeautifulSoup

from utils.db import NewsDatabase
from utils.data_quality import DataQualityEvaluator
from utils.credibility import CredibilityScorer
from model.predict import FakeNewsPredictor
from model.explain import PredictionExplainer, get_explainer

# Optional imports
try:
    from model.evaluate import (
        load_training_report, load_model_comparison,
        get_feature_importance, get_confusion_matrix_data,
        get_all_model_metrics, get_dataset_info
    )
    EVAL_AVAILABLE = True
except ImportError:
    EVAL_AVAILABLE = False

try:
    from utils.ner_extractor import NERExtractor
    ner_extractor = NERExtractor()
    NER_AVAILABLE = ner_extractor.available
except ImportError:
    NER_AVAILABLE = False
    ner_extractor = None


# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="🔍 Fake News Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ──────────────────────────────────────────────
# Custom CSS for Premium Look
# ──────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .main { font-family: 'Inter', sans-serif; }

    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 20px;
        color: white;
        text-align: center;
        box-shadow: 0 8px 32px rgba(102, 126, 234, 0.25);
        margin-bottom: 10px;
    }
    .metric-card h2 { font-size: 2.2em; margin: 0; font-weight: 700; }
    .metric-card p { margin: 5px 0 0 0; opacity: 0.9; font-size: 0.9em; }

    .metric-card.green {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        box-shadow: 0 8px 32px rgba(17, 153, 142, 0.25);
    }
    .metric-card.red {
        background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        box-shadow: 0 8px 32px rgba(235, 51, 73, 0.25);
    }
    .metric-card.blue {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        box-shadow: 0 8px 32px rgba(79, 172, 254, 0.25);
    }
    .metric-card.orange {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        box-shadow: 0 8px 32px rgba(240, 147, 251, 0.25);
    }

    .prediction-real {
        background: #d4edda; color: #155724;
        padding: 4px 12px; border-radius: 20px;
        font-weight: 600; font-size: 0.85em;
        display: inline-block;
    }
    .prediction-fake {
        background: #f8d7da; color: #721c24;
        padding: 4px 12px; border-radius: 20px;
        font-weight: 600; font-size: 0.85em;
        display: inline-block;
    }

    .stDataFrame { border-radius: 12px; overflow: hidden; }

    div[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    div[data-testid="stSidebar"] .stMarkdown { color: #e0e0e0; }

    h1, h2, h3 { font-family: 'Inter', sans-serif; }

    .quality-grade {
        font-size: 3em; font-weight: 800;
        text-align: center; margin: 10px 0;
    }
    .grade-a { color: #28a745; }
    .grade-b { color: #5cb85c; }
    .grade-c { color: #f0ad4e; }
    .grade-d { color: #d9534f; }
    .grade-f { color: #c9302c; }

    .explainer-word-fake {
        background: #f8d7da; color: #721c24;
        padding: 2px 8px; border-radius: 8px;
        margin: 2px; display: inline-block;
        font-size: 0.9em; font-weight: 500;
    }
    .explainer-word-real {
        background: #d4edda; color: #155724;
        padding: 2px 8px; border-radius: 8px;
        margin: 2px; display: inline-block;
        font-size: 0.9em; font-weight: 500;
    }

    .alert-critical {
        background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        color: white; padding: 12px 16px; border-radius: 10px;
        margin: 5px 0; font-weight: 500;
    }
    .alert-warning {
        background: linear-gradient(135deg, #f7971e 0%, #ffd200 100%);
        color: #333; padding: 12px 16px; border-radius: 10px;
        margin: 5px 0; font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Data Loading
# ──────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_data():
    """Load articles from database with 60-second caching."""
    db = NewsDatabase()
    df = db.get_all_articles(limit=1000)
    return df


@st.cache_data(ttl=60)
def load_stats():
    """Load summary statistics."""
    db = NewsDatabase()
    return db.get_stats()


@st.cache_data(ttl=60)
def load_quality_report():
    """Generate data quality report."""
    db = NewsDatabase()
    df = db.get_all_articles()
    evaluator = DataQualityEvaluator()
    return evaluator.evaluate(df)


@st.cache_data(ttl=60)
def load_pipeline_runs():
    """Load pipeline run history."""
    db = NewsDatabase()
    return db.get_pipeline_runs(limit=100)


@st.cache_data(ttl=60)
def load_alerts():
    """Load recent alerts."""
    db = NewsDatabase()
    return db.get_recent_alerts(limit=50)


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("# 🔍 Fake News Detector")
    st.markdown("*Production Grade System*")
    st.markdown("---")
    st.markdown("### Navigation")

    page = st.radio(
        "Select Page",
        [
            "📰 News Feed",
            "📊 Analytics",
            "🔬 Live Analyzer",
            "🧠 Model Insights",
            "📜 Pipeline History",
            "🏆 Source Credibility",
            "📋 Data Quality"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("### Filters")

    df = load_data()

    if not df.empty:
        # Source filter
        sources = ['All Sources'] + sorted(df['source'].dropna().unique().tolist())
        selected_source = st.selectbox("📌 Filter by Source", sources)

        # Prediction filter
        prediction_filter = st.selectbox(
            "🏷️ Filter by Prediction",
            ['All', 'REAL', 'FAKE', 'UNKNOWN']
        )

        # Sentiment filter
        sentiment_filter = st.selectbox(
            "💭 Filter by Sentiment",
            ['All', 'positive', 'negative', 'neutral']
        )

        # Apply filters
        if selected_source != 'All Sources':
            df = df[df['source'] == selected_source]
        if prediction_filter != 'All':
            df = df[df['prediction'] == prediction_filter]
        if sentiment_filter != 'All' and 'sentiment_label' in df.columns:
            df = df[df['sentiment_label'] == sentiment_filter]

        st.markdown("---")
        st.markdown(f"**Showing:** {len(df)} articles")
    else:
        selected_source = 'All Sources'
        st.info("No data yet. Run the pipeline first:\n`python main.py --once`")

    st.markdown("---")
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    
    # System info
    db_instance = NewsDatabase()
    st.markdown(f"💾 DB Size: `{db_instance.get_db_size()}`")
    st.markdown(
        "Built with ❤️ for BTP\n\n"
        "`import antigravity` 🚀"
    )


# ════════════════════════════════════════════════════
# PAGE 1: NEWS FEED
# ════════════════════════════════════════════════════
if page == "📰 News Feed":
    st.title("📰 Real-Time News Feed")
    st.caption(f"Last refreshed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    if df.empty:
        st.warning("No articles found. Run the pipeline first: `python main.py --once`")
        st.info("""
        **Quick Start:**
        1. Install dependencies: `pip install -r requirements.txt`
        2. Train the model: `python main.py --train`
        3. Run scraping pipeline: `python main.py --once`
        4. Launch dashboard: `streamlit run app.py`
        """)
    else:
        # Summary metrics
        stats = load_stats()
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""
            <div class="metric-card blue">
                <h2>{stats['total_articles']}</h2>
                <p>Total Articles</p>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="metric-card green">
                <h2>{stats['real_count']}</h2>
                <p>✅ Real News</p>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="metric-card red">
                <h2>{stats['fake_count']}</h2>
                <p>🚨 Fake News</p>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="metric-card orange">
                <h2>{stats['source_count']}</h2>
                <p>📡 Sources</p>
            </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # Articles table
        display_cols = ['title', 'source', 'prediction', 'confidence', 'sentiment_label', 'credibility_score', 'scraped_at']
        available_cols = [c for c in display_cols if c in df.columns]

        if available_cols:
            display_df = df[available_cols].copy()

            if 'confidence' in display_df.columns:
                display_df['confidence'] = display_df['confidence'].apply(
                    lambda x: f"{x:.1%}" if pd.notna(x) else "N/A"
                )
            if 'credibility_score' in display_df.columns:
                display_df['credibility_score'] = display_df['credibility_score'].apply(
                    lambda x: f"{x:.2f}" if pd.notna(x) else "N/A"
                )

            st.dataframe(
                display_df,
                use_container_width=True,
                height=500,
                column_config={
                    "title": st.column_config.TextColumn("📰 Title", width="large"),
                    "source": st.column_config.TextColumn("📡 Source", width="small"),
                    "prediction": st.column_config.TextColumn("🏷️ Prediction", width="small"),
                    "confidence": st.column_config.TextColumn("📊 Confidence", width="small"),
                    "sentiment_label": st.column_config.TextColumn("💭 Sentiment", width="small"),
                    "credibility_score": st.column_config.TextColumn("⭐ Credibility", width="small"),
                    "scraped_at": st.column_config.TextColumn("🕐 Scraped At", width="medium"),
                }
            )

        # Expandable article details
        st.markdown("### 📖 Article Details")
        for idx, row in df.head(10).iterrows():
            prediction_class = "prediction-real" if row.get('prediction') == 'REAL' else "prediction-fake"
            prediction_text = row.get('prediction', 'UNKNOWN')

            with st.expander(f"**{row.get('title', 'Untitled')[:80]}** — {row.get('source', 'Unknown')}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f'<span class="{prediction_class}">{prediction_text}</span>', unsafe_allow_html=True)
                with col2:
                    conf = row.get('confidence', 0)
                    st.metric("Confidence", f"{conf:.1%}" if pd.notna(conf) else "N/A")
                with col3:
                    st.metric("Sentiment", row.get('sentiment_label', 'N/A'))

                st.markdown(f"**Author:** {row.get('author', 'Unknown')}")
                st.markdown(f"**Date:** {row.get('date', 'N/A')}")
                st.markdown(f"**URL:** {row.get('url', 'N/A')}")

                # Show entities if available
                entities_str = row.get('entities', '')
                if entities_str and entities_str != '':
                    try:
                        entities = json.loads(entities_str)
                        if entities:
                            st.markdown("**🏷️ Named Entities:**")
                            for etype, values in entities.items():
                                st.markdown(f"  - **{etype.title()}:** {', '.join(values[:5])}")
                    except (json.JSONDecodeError, TypeError):
                        pass

                suspicious = row.get('suspicious_keywords', '')
                if suspicious:
                    st.warning(f"⚠️ Suspicious keywords: {suspicious}")

                text_preview = str(row.get('text', ''))[:500]
                if text_preview:
                    st.text_area("Article Preview", text_preview, height=100, disabled=True)


# ════════════════════════════════════════════════════
# PAGE 2: ANALYTICS
# ════════════════════════════════════════════════════
elif page == "📊 Analytics":
    st.title("📊 Analytics Dashboard")

    if df.empty:
        st.warning("No data available for analytics.")
    else:
        tab1, tab2, tab3 = st.tabs(["Predictions", "Sentiment", "Sources"])

        with tab1:
            st.subheader("Prediction Distribution")
            col1, col2 = st.columns(2)
            with col1:
                pred_counts = df['prediction'].value_counts()
                fig = px.pie(
                    values=pred_counts.values,
                    names=pred_counts.index,
                    color=pred_counts.index,
                    color_discrete_map={'REAL': '#28a745', 'FAKE': '#dc3545', 'UNKNOWN': '#6c757d'},
                    title="Real vs Fake Distribution",
                    hole=0.4,
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(font_family="Inter")
                st.plotly_chart(fig, use_container_width=True)

            with col2:
                if 'confidence' in df.columns:
                    fig = px.histogram(
                        df, x='confidence',
                        color='prediction',
                        color_discrete_map={'REAL': '#28a745', 'FAKE': '#dc3545', 'UNKNOWN': '#6c757d'},
                        title="Confidence Score Distribution",
                        nbins=20,
                        barmode='overlay',
                        opacity=0.7,
                    )
                    fig.update_layout(font_family="Inter")
                    st.plotly_chart(fig, use_container_width=True)

            # Predictions by source
            st.subheader("Predictions by Source")
            if 'source' in df.columns and 'prediction' in df.columns:
                source_pred = df.groupby(['source', 'prediction']).size().reset_index(name='count')
                fig = px.bar(
                    source_pred, x='source', y='count', color='prediction',
                    color_discrete_map={'REAL': '#28a745', 'FAKE': '#dc3545', 'UNKNOWN': '#6c757d'},
                    title="Prediction Breakdown by Source",
                    barmode='group',
                )
                fig.update_layout(font_family="Inter", xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

        with tab2:
            st.subheader("Sentiment Analysis")
            col1, col2 = st.columns(2)
            with col1:
                if 'sentiment_label' in df.columns:
                    sent_counts = df['sentiment_label'].value_counts()
                    fig = px.pie(
                        values=sent_counts.values,
                        names=sent_counts.index,
                        color=sent_counts.index,
                        color_discrete_map={
                            'positive': '#28a745', 'negative': '#dc3545', 'neutral': '#ffc107'
                        },
                        title="Sentiment Distribution",
                        hole=0.4,
                    )
                    fig.update_traces(textposition='inside', textinfo='percent+label')
                    fig.update_layout(font_family="Inter")
                    st.plotly_chart(fig, use_container_width=True)

            with col2:
                if 'sentiment_polarity' in df.columns:
                    fig = px.histogram(
                        df, x='sentiment_polarity',
                        color='sentiment_label',
                        color_discrete_map={
                            'positive': '#28a745', 'negative': '#dc3545', 'neutral': '#ffc107'
                        },
                        title="Sentiment Polarity Distribution",
                        nbins=30,
                        barmode='overlay',
                        opacity=0.7,
                    )
                    fig.update_layout(font_family="Inter")
                    st.plotly_chart(fig, use_container_width=True)

            # Sentiment vs Prediction
            st.subheader("Sentiment vs Prediction")
            if 'sentiment_label' in df.columns and 'prediction' in df.columns:
                cross = df.groupby(['prediction', 'sentiment_label']).size().reset_index(name='count')
                fig = px.bar(
                    cross, x='prediction', y='count', color='sentiment_label',
                    color_discrete_map={
                        'positive': '#28a745', 'negative': '#dc3545', 'neutral': '#ffc107'
                    },
                    title="Sentiment Breakdown by Prediction",
                    barmode='group',
                )
                fig.update_layout(font_family="Inter")
                st.plotly_chart(fig, use_container_width=True)

        with tab3:
            st.subheader("Articles per Source")
            if 'source' in df.columns:
                source_counts = df['source'].value_counts()
                fig = px.bar(
                    x=source_counts.index, y=source_counts.values,
                    title="Number of Articles per Source",
                    labels={'x': 'Source', 'y': 'Article Count'},
                    color=source_counts.values,
                    color_continuous_scale='Viridis',
                )
                fig.update_layout(font_family="Inter", xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════
# PAGE 3: LIVE ANALYZER (NEW)
# ════════════════════════════════════════════════════
elif page == "🔬 Live Analyzer":
    st.title("🔬 Analyze Any Article")
    st.caption("Paste article text or a URL — get instant prediction with explainability")

    input_method = st.radio(
        "Input Method", ["📝 Paste Text", "🔗 Enter URL"],
        horizontal=True
    )

    article_text = ""

    if input_method == "📝 Paste Text":
        article_text = st.text_area(
            "Paste your article text here:",
            height=200,
            placeholder="Enter or paste a news article, headline, or claim to analyze..."
        )
    else:
        url = st.text_input(
            "Enter article URL:",
            placeholder="https://example.com/news-article"
        )
        if url and st.button("🕷️ Scrape Article"):
            try:
                with st.spinner("Scraping article..."):
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                    }
                    response = requests.get(url, headers=headers, timeout=10)
                    soup = BeautifulSoup(response.text, 'lxml')
                    
                    # Extract title
                    title_tag = soup.find('h1')
                    title = title_tag.get_text(strip=True) if title_tag else ""
                    
                    # Extract body paragraphs
                    paragraphs = soup.find_all('p')
                    body = ' '.join([p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 30])
                    
                    article_text = f"{title}\n\n{body}"
                    
                    if len(article_text.strip()) < 30:
                        st.error("Could not extract sufficient text from this URL.")
                        article_text = ""
                    else:
                        st.success(f"✓ Scraped {len(article_text)} characters")
                        st.text_area("Extracted Text:", article_text[:2000], height=150, disabled=True)
            except Exception as e:
                st.error(f"Failed to scrape URL: {e}")

    if article_text and st.button("🔍 Analyze Article", type="primary"):
        with st.spinner("Analyzing..."):
            # Get explainer
            explainer = get_explainer()

            if not explainer.is_available():
                st.error("Model not loaded. Please train the model first: `python main.py --train`")
            else:
                # Get explanation
                result = explainer.explain(article_text, method='tfidf', top_n=20)

                st.markdown("---")

                # ── Prediction Result ──
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if result['prediction'] == 'FAKE':
                        st.markdown(f"""
                        <div class="metric-card red">
                            <h2>🚨 FAKE</h2>
                            <p>Predicted Classification</p>
                        </div>""", unsafe_allow_html=True)
                    elif result['prediction'] == 'REAL':
                        st.markdown(f"""
                        <div class="metric-card green">
                            <h2>✅ REAL</h2>
                            <p>Predicted Classification</p>
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="metric-card">
                            <h2>❓ UNKNOWN</h2>
                            <p>Predicted Classification</p>
                        </div>""", unsafe_allow_html=True)

                with col2:
                    confidence_pct = result['confidence'] * 100
                    st.markdown(f"""
                    <div class="metric-card blue">
                        <h2>{confidence_pct:.1f}%</h2>
                        <p>Confidence Score</p>
                    </div>""", unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="metric-card orange">
                        <h2>{len(result['top_words'])}</h2>
                        <p>Key Signals Found</p>
                    </div>""", unsafe_allow_html=True)

                # ── Explanation Summary ──
                st.markdown("### 📝 Explanation")
                st.info(result['summary'])

                # ── Word Importance Visualization ──
                st.markdown("### 🔑 Key Word Contributions")
                
                if result['top_words']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**🟢 REAL Indicators**")
                        if result['real_words']:
                            for word, score in result['real_words'][:10]:
                                st.markdown(
                                    f'<span class="explainer-word-real">{word} ({score:+.3f})</span>',
                                    unsafe_allow_html=True
                                )
                        else:
                            st.caption("No strong credibility signals found")
                    
                    with col2:
                        st.markdown("**🔴 FAKE Indicators**")
                        if result['fake_words']:
                            for word, score in result['fake_words'][:10]:
                                st.markdown(
                                    f'<span class="explainer-word-fake">{word} ({score:+.3f})</span>',
                                    unsafe_allow_html=True
                                )
                        else:
                            st.caption("No strong fake signals found")

                    # Bar chart of word contributions
                    words = [w for w, _ in result['top_words'][:15]]
                    scores = [s for _, s in result['top_words'][:15]]
                    colors = ['#dc3545' if s < 0 else '#28a745' for s in scores]
                    
                    fig = go.Figure(go.Bar(
                        x=scores, y=words,
                        orientation='h',
                        marker_color=colors,
                        text=[f"{s:+.3f}" for s in scores],
                        textposition='outside',
                    ))
                    fig.update_layout(
                        title="Word Importance Scores",
                        xaxis_title="Contribution (← FAKE | REAL →)",
                        yaxis={'categoryorder': 'total ascending'},
                        height=450,
                        font_family="Inter",
                        showlegend=False,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                # ── NER if available ──
                if NER_AVAILABLE and ner_extractor:
                    st.markdown("### 🏷️ Named Entities Detected")
                    entities = ner_extractor.extract_key_entities(article_text)
                    has_entities = False
                    for etype, values in entities.items():
                        if values:
                            has_entities = True
                            st.markdown(f"**{etype.title()}:** {', '.join(values[:10])}")
                    if not has_entities:
                        st.caption("No named entities detected")
                
                # ── Sentiment ──
                from utils.sentiment import SentimentAnalyzer
                sentiment = SentimentAnalyzer.analyze(article_text)
                st.markdown("### 💭 Sentiment Analysis")
                scol1, scol2, scol3 = st.columns(3)
                with scol1:
                    st.metric("Polarity", f"{sentiment['polarity']:+.3f}")
                with scol2:
                    st.metric("Subjectivity", f"{sentiment['subjectivity']:.3f}")
                with scol3:
                    st.metric("Label", sentiment['label'].capitalize())


# ════════════════════════════════════════════════════
# PAGE 4: MODEL INSIGHTS (NEW)
# ════════════════════════════════════════════════════
elif page == "🧠 Model Insights":
    st.title("🧠 Model Insights & Performance")

    if not EVAL_AVAILABLE:
        st.error("Model evaluation module not found.")
    else:
        report = load_training_report()
        
        if not report:
            st.warning("No training report found. Train the model first: `python main.py --train`")
            st.code("python main.py --train")
        else:
            # ── Model Info Header ──
            st.markdown(f"**🏆 Best Model:** `{report.get('best_model', 'N/A')}`")
            st.markdown(f"**📅 Trained at:** `{report.get('trained_at', 'N/A')}`")
            
            tab1, tab2, tab3, tab4 = st.tabs(["📊 Comparison", "📈 Confusion Matrix", "🔑 Feature Importance", "📦 Dataset"])

            with tab1:
                st.subheader("Model Comparison")
                metrics = get_all_model_metrics()
                
                if metrics:
                    # Comparison table
                    comp_data = []
                    for m in metrics:
                        comp_data.append({
                            'Model': ('🏆 ' if m['is_best'] else '') + m['model_name'],
                            'Test Accuracy': f"{m['test_accuracy']:.4f}",
                            'Test F1': f"{m['test_f1']:.4f}",
                            'Test Precision': f"{m['test_precision']:.4f}",
                            'Test Recall': f"{m['test_recall']:.4f}",
                            'ROC-AUC': f"{m['test_roc_auc']:.4f}",
                            'CV Accuracy': f"{m['cv_accuracy_mean']:.4f}±{m['cv_accuracy_std']:.4f}",
                        })
                    
                    st.dataframe(pd.DataFrame(comp_data), use_container_width=True)
                    
                    # Visual comparison bar chart
                    model_names = [m['model_name'] for m in metrics]
                    fig = go.Figure()
                    
                    for metric_name, metric_key, color in [
                        ('Accuracy', 'test_accuracy', '#4facfe'),
                        ('F1 Score', 'test_f1', '#28a745'),
                        ('Precision', 'test_precision', '#ffc107'),
                        ('Recall', 'test_recall', '#dc3545'),
                        ('ROC-AUC', 'test_roc_auc', '#667eea'),
                    ]:
                        values = [m[metric_key] for m in metrics]
                        fig.add_trace(go.Bar(
                            name=metric_name, x=model_names, y=values,
                            marker_color=color, text=[f"{v:.3f}" for v in values],
                            textposition='outside'
                        ))
                    
                    fig.update_layout(
                        title="Model Performance Comparison",
                        barmode='group',
                        font_family="Inter",
                        height=450,
                        yaxis_range=[0, 1.1],
                    )
                    st.plotly_chart(fig, use_container_width=True)

            with tab2:
                st.subheader("Confusion Matrix")
                cm_data = get_confusion_matrix_data()
                
                if cm_data:
                    cm = cm_data['matrix']
                    labels = cm_data['labels']
                    
                    fig = go.Figure(data=go.Heatmap(
                        z=cm,
                        x=labels,
                        y=labels,
                        text=[[str(val) for val in row] for row in cm],
                        texttemplate="%{text}",
                        textfont={"size": 20},
                        colorscale='Blues',
                    ))
                    fig.update_layout(
                        title=f"Confusion Matrix — {cm_data['model_name']}",
                        xaxis_title="Predicted",
                        yaxis_title="Actual",
                        font_family="Inter",
                        height=400,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Explanation
                    tn, fp = cm[0]
                    fn, tp = cm[1]
                    st.markdown(f"""
                    | Metric | Value |
                    |--------|-------|
                    | True Positives (Real → Real) | {tp} |
                    | True Negatives (Fake → Fake) | {tn} |
                    | False Positives (Fake → Real) | {fp} |
                    | False Negatives (Real → Fake) | {fn} |
                    """)

            with tab3:
                st.subheader("Feature Importance — Top Words")
                features = get_feature_importance(top_n=20)
                
                if features['fake_indicators'] or features['real_indicators']:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**🔴 FAKE Indicators** (words that signal fake news)")
                        if features['fake_indicators']:
                            words = [w for w, _ in features['fake_indicators'][:15]]
                            scores = [abs(s) for _, s in features['fake_indicators'][:15]]
                            fig = px.bar(
                                x=scores, y=words, orientation='h',
                                title="Strongest FAKE Signals",
                                color_discrete_sequence=['#dc3545'],
                            )
                            fig.update_layout(
                                yaxis={'categoryorder': 'total ascending'},
                                height=400, font_family="Inter"
                            )
                            st.plotly_chart(fig, use_container_width=True)
                    
                    with col2:
                        st.markdown("**🟢 REAL Indicators** (words that signal real news)")
                        if features['real_indicators']:
                            words = [w for w, _ in features['real_indicators'][:15]]
                            scores = [s for _, s in features['real_indicators'][:15]]
                            fig = px.bar(
                                x=scores, y=words, orientation='h',
                                title="Strongest REAL Signals",
                                color_discrete_sequence=['#28a745'],
                            )
                            fig.update_layout(
                                yaxis={'categoryorder': 'total ascending'},
                                height=400, font_family="Inter"
                            )
                            st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No feature importance data available. Train the model first.")

            with tab4:
                st.subheader("Training Dataset Info")
                ds_info = get_dataset_info()
                
                if ds_info:
                    c1, c2, c3, c4 = st.columns(4)
                    with c1:
                        st.metric("Total Samples", ds_info.get('total_samples', 'N/A'))
                    with c2:
                        st.metric("REAL Articles", ds_info.get('real_count', 'N/A'))
                    with c3:
                        st.metric("FAKE Articles", ds_info.get('fake_count', 'N/A'))
                    with c4:
                        st.metric("TF-IDF Features", ds_info.get('tfidf_features', 'N/A'))
                    
                    st.markdown("---")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.metric("Train Set", ds_info.get('train_size', 'N/A'))
                    with c2:
                        st.metric("Validation Set", ds_info.get('val_size', 'N/A'))
                    with c3:
                        st.metric("Test Set", ds_info.get('test_size', 'N/A'))
                    
                    # Label balance pie
                    if ds_info.get('real_count') and ds_info.get('fake_count'):
                        fig = px.pie(
                            values=[ds_info['real_count'], ds_info['fake_count']],
                            names=['REAL', 'FAKE'],
                            color_discrete_map={'REAL': '#28a745', 'FAKE': '#dc3545'},
                            title="Dataset Label Distribution",
                            hole=0.4,
                        )
                        fig.update_layout(font_family="Inter")
                        st.plotly_chart(fig, use_container_width=True)


# ════════════════════════════════════════════════════
# PAGE 5: PIPELINE HISTORY (NEW)
# ════════════════════════════════════════════════════
elif page == "📜 Pipeline History":
    st.title("📜 Pipeline Run History")

    runs_df = load_pipeline_runs()
    
    if runs_df.empty:
        st.warning("No pipeline runs recorded yet. Run the pipeline first: `python main.py --once`")
    else:
        # Summary metrics
        total_runs = len(runs_df)
        total_scraped = int(runs_df['articles_scraped'].sum())
        avg_duration = runs_df['duration_seconds'].mean()
        last_run = runs_df.iloc[0]['completed_at'] if 'completed_at' in runs_df.columns else 'N/A'

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""
            <div class="metric-card blue">
                <h2>{total_runs}</h2>
                <p>Total Runs</p>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="metric-card green">
                <h2>{total_scraped}</h2>
                <p>Total Scraped</p>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="metric-card orange">
                <h2>{avg_duration:.0f}s</h2>
                <p>Avg Duration</p>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="metric-card">
                <h2>{runs_df.iloc[0].get('quality_grade', 'N/A')}</h2>
                <p>Latest Grade</p>
            </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # Run history table
        st.subheader("📋 Run Log")
        display_cols = ['started_at', 'articles_scraped', 'articles_stored',
                       'fake_count', 'real_count', 'quality_grade', 
                       'quality_score', 'duration_seconds', 'status']
        avail_cols = [c for c in display_cols if c in runs_df.columns]
        st.dataframe(runs_df[avail_cols], use_container_width=True)

        # Trend charts
        st.subheader("📈 Trends Over Time")
        
        if len(runs_df) > 1:
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.line(
                    runs_df.sort_values('started_at'),
                    x='started_at', y='articles_scraped',
                    title="Articles Scraped Per Run",
                    markers=True,
                )
                fig.update_layout(font_family="Inter")
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.line(
                    runs_df.sort_values('started_at'),
                    x='started_at', y=['fake_count', 'real_count'],
                    title="Fake vs Real Per Run",
                    markers=True,
                    color_discrete_map={'fake_count': '#dc3545', 'real_count': '#28a745'},
                )
                fig.update_layout(font_family="Inter")
                st.plotly_chart(fig, use_container_width=True)
        
        # Alerts section
        st.markdown("---")
        st.subheader("🚨 Recent Alerts")
        alerts_df = load_alerts()
        
        if alerts_df.empty:
            st.success("✅ No alerts — all systems normal")
        else:
            for _, alert in alerts_df.head(10).iterrows():
                severity = alert.get('severity', 'info')
                css_class = 'alert-critical' if severity == 'critical' else 'alert-warning'
                st.markdown(
                    f'<div class="{css_class}">{alert.get("message", "")}</div>',
                    unsafe_allow_html=True
                )


# ════════════════════════════════════════════════════
# PAGE 6: SOURCE CREDIBILITY
# ════════════════════════════════════════════════════
elif page == "🏆 Source Credibility":
    st.title("🏆 Source Credibility Leaderboard")

    if df.empty:
        st.warning("No data available.")
    else:
        scorer = CredibilityScorer()
        articles = df.to_dict('records')
        scores = scorer.score_all_sources(articles)

        if scores:
            cred_data = []
            for source, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
                source_df = df[df['source'] == source]
                fake_pct = (source_df['prediction'] == 'FAKE').mean() * 100 if len(source_df) > 0 else 0
                cred_data.append({
                    'Source': source,
                    'Credibility Score': round(score, 3),
                    'Label': scorer.get_credibility_label(score),
                    'Articles': len(source_df),
                    'Fake Rate': f"{fake_pct:.1f}%",
                })

            cred_df = pd.DataFrame(cred_data)

            # Visual bar chart
            fig = px.bar(
                cred_df, x='Credibility Score', y='Source',
                orientation='h',
                color='Credibility Score',
                color_continuous_scale='RdYlGn',
                range_color=[0, 1],
                title="Source Credibility Ranking",
                text='Label',
            )
            fig.update_layout(
                font_family="Inter",
                yaxis={'categoryorder': 'total ascending'},
                height=400,
            )
            st.plotly_chart(fig, use_container_width=True)

            st.dataframe(
                cred_df,
                use_container_width=True,
                column_config={
                    "Source": st.column_config.TextColumn("📡 Source"),
                    "Credibility Score": st.column_config.ProgressColumn(
                        "⭐ Score", min_value=0, max_value=1, format="%.3f"
                    ),
                    "Label": st.column_config.TextColumn("🏷️ Rating"),
                    "Articles": st.column_config.NumberColumn("📰 Articles"),
                    "Fake Rate": st.column_config.TextColumn("🚨 Fake Rate"),
                }
            )
        else:
            st.info("No credibility data available. Run the pipeline first.")


# ════════════════════════════════════════════════════
# PAGE 7: DATA QUALITY
# ════════════════════════════════════════════════════
elif page == "📋 Data Quality":
    st.title("📋 Data Quality Report")

    report = load_quality_report()

    if report['total_records'] == 0:
        st.warning("No data available for quality assessment.")
    else:
        # Grade display
        grade = report['grade']
        grade_class = f"grade-{grade.lower()}"
        st.markdown(
            f'<div class="quality-grade {grade_class}">Grade: {grade}</div>',
            unsafe_allow_html=True
        )

        # Overall score gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=report['overall_score'],
            title={'text': "Overall Quality Score"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#667eea"},
                'steps': [
                    {'range': [0, 40], 'color': "#f8d7da"},
                    {'range': [40, 60], 'color': "#fff3cd"},
                    {'range': [60, 75], 'color': "#d4edda"},
                    {'range': [75, 100], 'color': "#c3e6cb"},
                ],
            }
        ))
        fig.update_layout(height=300, font_family="Inter")
        st.plotly_chart(fig, use_container_width=True)

        # Quality dimensions
        st.markdown("---")
        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric("📦 Completeness", f"{report['completeness']['overall']:.1f}%")
            with st.expander("Details"):
                for field, pct in report['completeness'].get('per_field', {}).items():
                    st.progress(pct / 100, text=f"{field}: {pct:.0f}%")

        with c2:
            st.metric("🎯 Accuracy", f"{report['accuracy']['overall']:.1f}%")
            with st.expander("Details"):
                for check, pct in report['accuracy'].get('details', {}).items():
                    st.progress(pct / 100, text=f"{check}: {pct:.0f}%")

        with c3:
            st.metric("🔄 Consistency", f"{report['consistency']['overall']:.1f}%")
            with st.expander("Details"):
                for check, pct in report['consistency'].get('details', {}).items():
                    st.progress(pct / 100, text=f"{check}: {pct:.0f}%")

        with c4:
            st.metric("⏱️ Freshness", f"{report['freshness']['overall']:.1f}%")
            with st.expander("Details"):
                details = report['freshness'].get('details', {})
                st.write(f"Fresh articles: {details.get('fresh_articles_pct', 'N/A')}%")
                st.write(f"Newest: {details.get('newest_article', 'N/A')}")
                st.write(f"Oldest: {details.get('oldest_article', 'N/A')}")
                avg_age = details.get('avg_age_hours')
                if avg_age:
                    st.write(f"Avg age: {avg_age:.1f} hours")

        st.markdown("---")
        st.metric("📊 Total Records", report['total_records'])
