"""
Professional PPT Generator for Fake News Detection System
Author: Satyam Yadav (22CD3025)
Guide: Prof. Pallabi Saikia
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

# ----------------- Theme -----------------
NAVY = RGBColor(0x0B, 0x1F, 0x3A)         # deep navy
ACCENT = RGBColor(0x00, 0xB4, 0xD8)        # cyan
ACCENT_DARK = RGBColor(0x00, 0x77, 0xB6)   # dark cyan
GOLD = RGBColor(0xF4, 0xA2, 0x61)          # accent gold
GREEN = RGBColor(0x2A, 0x9D, 0x8F)
RED = RGBColor(0xE7, 0x6F, 0x51)
LIGHT = RGBColor(0xF7, 0xF9, 0xFC)
GREY = RGBColor(0x6C, 0x75, 0x7D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT = RGBColor(0x1F, 0x2A, 0x44)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


# ----------------- Helpers -----------------
def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, line=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if not line:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = fill_color
    shape.shadow.inherit = False
    return shape


def add_text(slide, left, top, width, height, text, *,
             size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
             font="Calibri", anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, *,
                size=16, color=TEXT, bullet_color=ACCENT, font="Calibri",
                line_spacing=1.25):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_top = Inches(0.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = line_spacing
        p.space_after = Pt(6)
        # bullet glyph
        r1 = p.add_run()
        r1.text = "▸  "
        r1.font.name = font
        r1.font.size = Pt(size)
        r1.font.bold = True
        r1.font.color.rgb = bullet_color
        # text
        r2 = p.add_run()
        r2.text = item
        r2.font.name = font
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
    return tb


def add_header_band(slide, title_text, subtitle_text=None):
    # Top navy band
    add_rect(slide, 0, 0, SLIDE_W, Inches(1.1), NAVY)
    # Accent thin stripe
    add_rect(slide, 0, Inches(1.1), SLIDE_W, Inches(0.08), ACCENT)
    # Title text
    add_text(slide, Inches(0.55), Inches(0.18), Inches(11.0), Inches(0.6),
             title_text, size=30, bold=True, color=WHITE,
             anchor=MSO_ANCHOR.MIDDLE)
    if subtitle_text:
        add_text(slide, Inches(0.55), Inches(0.66), Inches(11.0), Inches(0.4),
                 subtitle_text, size=14, color=RGBColor(0xCF, 0xE8, 0xFF))


def add_footer(slide, page_num, total=15):
    add_rect(slide, 0, Inches(7.18), SLIDE_W, Inches(0.32), NAVY)
    add_text(slide, Inches(0.4), Inches(7.18), Inches(7.0), Inches(0.32),
             "Fake News Detection  •  Satyam Yadav (22CD3025)  •  Guide: Prof. Pallabi Saikia",
             size=10, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, Inches(11.7), Inches(7.18), Inches(1.3), Inches(0.32),
             f"{page_num} / {total}", size=10, color=WHITE,
             align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def add_card(slide, left, top, width, height, title, body, *,
             accent=ACCENT, title_size=16, body_size=12):
    # card shadow/background
    card = add_rect(slide, left, top, width, height, WHITE)
    card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
    # accent stripe on top
    add_rect(slide, left, top, width, Inches(0.12), accent)
    add_text(slide, left + Inches(0.18), top + Inches(0.18),
             width - Inches(0.3), Inches(0.4),
             title, size=title_size, bold=True, color=NAVY)
    add_text(slide, left + Inches(0.18), top + Inches(0.66),
             width - Inches(0.3), height - Inches(0.8),
             body, size=body_size, color=TEXT)


def add_stat(slide, left, top, width, height, number, label, accent=ACCENT):
    add_rect(slide, left, top, width, height, NAVY)
    add_rect(slide, left, top + height - Inches(0.1), width, Inches(0.1), accent)
    add_text(slide, left, top + Inches(0.2), width, Inches(0.9),
             number, size=36, bold=True, color=WHITE,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, left, top + Inches(1.05), width, Inches(0.4),
             label, size=11, color=RGBColor(0xCF, 0xE8, 0xFF),
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


# ================================================================
# BUILD PRESENTATION
# ================================================================
def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # ----------- Slide 1: Title -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, NAVY)
    # diagonal accent
    tri = s.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE, Inches(8.5), Inches(0),
                             Inches(4.83), Inches(7.5))
    tri.fill.solid(); tri.fill.fore_color.rgb = ACCENT_DARK
    tri.line.fill.background()
    tri.rotation = 180
    # accent bar
    add_rect(s, Inches(0.7), Inches(1.4), Inches(0.15), Inches(2.6), ACCENT)
    # Kicker
    add_text(s, Inches(0.95), Inches(1.4), Inches(8), Inches(0.5),
             "B.TECH PROJECT   •   2025-26", size=14, bold=True, color=ACCENT)
    # Main title
    add_text(s, Inches(0.95), Inches(1.85), Inches(11), Inches(1.6),
             "Fake News Detection", size=54, bold=True, color=WHITE)
    add_text(s, Inches(0.95), Inches(2.75), Inches(11), Inches(1.0),
             "using Real-Time Web Scraping & Machine Learning",
             size=26, color=RGBColor(0xCF, 0xE8, 0xFF))
    # divider
    add_rect(s, Inches(0.95), Inches(3.95), Inches(5.5), Inches(0.03), ACCENT)
    # Presented by
    add_text(s, Inches(0.95), Inches(4.1), Inches(8), Inches(0.4),
             "Presented By", size=13, bold=True, color=ACCENT)
    add_text(s, Inches(0.95), Inches(4.45), Inches(8), Inches(0.55),
             "Satyam Yadav", size=26, bold=True, color=WHITE)
    add_text(s, Inches(0.95), Inches(4.95), Inches(8), Inches(0.4),
             "Roll No: 22CD3025   •   B.Tech, Computer Science",
             size=14, color=RGBColor(0xCF, 0xE8, 0xFF))
    # Under
    add_text(s, Inches(0.95), Inches(5.65), Inches(8), Inches(0.4),
             "Under the Guidance of", size=13, bold=True, color=ACCENT)
    add_text(s, Inches(0.95), Inches(6.0), Inches(8), Inches(0.5),
             "Prof. Pallabi Saikia", size=22, bold=True, color=WHITE)
    # Department footer
    add_rect(s, 0, Inches(7.18), SLIDE_W, Inches(0.32),
             RGBColor(0x07, 0x14, 0x28))
    add_text(s, Inches(0.5), Inches(7.18), Inches(12), Inches(0.32),
             "Department of Computer Science & Engineering",
             size=11, color=WHITE, anchor=MSO_ANCHOR.MIDDLE,
             align=PP_ALIGN.CENTER)

    # ----------- Slide 2: Agenda / Outline -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Presentation Outline",
                    "A walkthrough of the end-to-end system")
    items = [
        ("01", "Problem Statement", "Why fake news detection matters"),
        ("02", "Objectives & Scope", "Goals and deliverables"),
        ("03", "Literature & Motivation", "Existing work and gaps"),
        ("04", "System Architecture", "8-stage data pipeline"),
        ("05", "Web Scraping Framework", "10 news sources covered"),
        ("06", "ML Model & Training", "TF-IDF + classifiers"),
        ("07", "NLP & Analytics", "Sentiment, credibility, dedup"),
        ("08", "Dashboard", "Streamlit real-time UI"),
        ("09", "Data Quality", "Completeness to freshness"),
        ("10", "Results & Future Work", "Findings and roadmap"),
    ]
    cols = 2
    col_w = Inches(6.0)
    row_h = Inches(0.9)
    start_x = Inches(0.55)
    start_y = Inches(1.5)
    gap_x = Inches(0.25)
    for i, (num, title, desc) in enumerate(items):
        r, c = divmod(i, cols)
        x = start_x + c * (col_w + gap_x)
        y = start_y + r * (row_h + Inches(0.12))
        # numeric circle
        circ = s.shapes.add_shape(MSO_SHAPE.OVAL, x, y + Inches(0.1),
                                  Inches(0.7), Inches(0.7))
        circ.fill.solid(); circ.fill.fore_color.rgb = NAVY
        circ.line.fill.background()
        add_text(s, x, y + Inches(0.1), Inches(0.7), Inches(0.7),
                 num, size=16, bold=True, color=ACCENT,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x + Inches(0.85), y + Inches(0.08),
                 col_w - Inches(0.85), Inches(0.4),
                 title, size=16, bold=True, color=NAVY)
        add_text(s, x + Inches(0.85), y + Inches(0.45),
                 col_w - Inches(0.85), Inches(0.4),
                 desc, size=11, color=GREY)
    add_footer(s, 2)

    # ----------- Slide 3: Problem Statement -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Problem Statement",
                    "The growing impact of misinformation online")
    # Left: big quote panel
    add_rect(s, Inches(0.55), Inches(1.45), Inches(5.5), Inches(5.4), NAVY)
    add_rect(s, Inches(0.55), Inches(1.45), Inches(0.15), Inches(5.4), ACCENT)
    add_text(s, Inches(0.9), Inches(1.7), Inches(4.9), Inches(0.5),
             "THE CHALLENGE", size=12, bold=True, color=ACCENT)
    add_text(s, Inches(0.9), Inches(2.1), Inches(4.9), Inches(2.8),
             "Fake news spreads 6× faster than real news on social platforms, "
             "shaping public opinion, influencing elections, and eroding trust "
             "in journalism.",
             size=18, color=WHITE)
    add_text(s, Inches(0.9), Inches(5.0), Inches(4.9), Inches(1.6),
             "Manual fact-checking cannot scale with the volume of "
             "articles published every minute across thousands of sources.",
             size=14, color=RGBColor(0xCF, 0xE8, 0xFF))
    # Right: 3 pain points
    pains = [
        ("Scale", "Millions of articles published daily across global outlets.",
         RED),
        ("Speed", "Misinformation spreads within minutes before review.",
         GOLD),
        ("Trust", "Readers struggle to distinguish credible from fake sources.",
         ACCENT_DARK),
    ]
    for i, (t, d, col) in enumerate(pains):
        top = Inches(1.5 + i * 1.82)
        add_card(s, Inches(6.35), top, Inches(6.4), Inches(1.65),
                 t, d, accent=col, title_size=18, body_size=13)
    add_footer(s, 3)

    # ----------- Slide 4: Objectives -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Project Objectives",
                    "What the system aims to achieve")
    objs = [
        ("01", "Real-time Data Collection",
         "Scrape 10 diverse news sources (Reuters, BBC, CNN, NDTV, etc.) "
         "using both static and dynamic scrapers.", ACCENT),
        ("02", "Fake News Classification",
         "Train ML models (Logistic Regression, Naive Bayes) on TF-IDF "
         "features to label articles as REAL or FAKE with confidence scores.",
         GREEN),
        ("03", "Contextual Analytics",
         "Enrich predictions with sentiment analysis, suspicious keyword "
         "detection, duplicate detection, and source credibility scoring.",
         GOLD),
        ("04", "Interactive Dashboard",
         "Deliver a Streamlit + Plotly dashboard for live monitoring, "
         "filtering, and data quality reporting.", ACCENT_DARK),
    ]
    for i, (num, title, desc, color) in enumerate(objs):
        r, c = divmod(i, 2)
        x = Inches(0.55) + c * Inches(6.2)
        y = Inches(1.5) + r * Inches(2.7)
        card = add_rect(s, x, y, Inches(6.0), Inches(2.5), WHITE)
        card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, Inches(0.15), Inches(2.5), color)
        add_text(s, x + Inches(0.35), y + Inches(0.15),
                 Inches(1.2), Inches(0.5),
                 num, size=28, bold=True, color=color)
        add_text(s, x + Inches(0.35), y + Inches(0.75),
                 Inches(5.5), Inches(0.4),
                 title, size=18, bold=True, color=NAVY)
        add_text(s, x + Inches(0.35), y + Inches(1.2),
                 Inches(5.5), Inches(1.2),
                 desc, size=12, color=TEXT)
    add_footer(s, 4)

    # ----------- Slide 5: Literature Review / Motivation -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Literature Review & Motivation",
                    "Prior work and the identified research gap")
    # Left column: prior work
    add_text(s, Inches(0.55), Inches(1.5), Inches(6.0), Inches(0.5),
             "EXISTING APPROACHES", size=13, bold=True, color=ACCENT_DARK)
    items = [
        "Shu et al. (2017) — Social context features for fake news on Twitter.",
        "Pérez-Rosas et al. — Linguistic cues & stylistic features for detection.",
        "BERT / Transformer-based classifiers — high accuracy on benchmark datasets.",
        "Hybrid approaches combining user, content, and network signals.",
    ]
    add_bullets(s, Inches(0.55), Inches(2.0), Inches(6.0), Inches(4.5),
                items, size=13, bullet_color=ACCENT_DARK)
    # Right column: gap box
    add_rect(s, Inches(6.9), Inches(1.5), Inches(5.9), Inches(5.3), NAVY)
    add_rect(s, Inches(6.9), Inches(1.5), Inches(0.15), Inches(5.3), GOLD)
    add_text(s, Inches(7.2), Inches(1.7), Inches(5.5), Inches(0.4),
             "RESEARCH GAP", size=13, bold=True, color=GOLD)
    add_text(s, Inches(7.2), Inches(2.1), Inches(5.5), Inches(0.6),
             "The Missing Link", size=22, bold=True, color=WHITE)
    gap_items = [
        "Most studies use offline, cleaned datasets — not real-time streams.",
        "Little focus on end-to-end integration with live web scrapers.",
        "Credibility and data quality metrics are rarely exposed to users.",
        "Deployment-ready, interpretable dashboards are under-explored.",
    ]
    add_bullets(s, Inches(7.2), Inches(2.9), Inches(5.5), Inches(3.6),
                gap_items, size=12, color=WHITE, bullet_color=GOLD)
    add_footer(s, 5)

    # ----------- Slide 6: System Architecture -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "System Architecture",
                    "End-to-end 8-stage pipeline")
    # Pipeline stages across the slide
    stages = [
        ("1", "Scrapers", "Static + Dynamic", ACCENT),
        ("2", "Clean", "Text preprocessing", ACCENT_DARK),
        ("3", "Vectorize", "TF-IDF features", NAVY),
        ("4", "Classify", "Real / Fake", GREEN),
        ("5", "Enrich", "Sentiment, Dedup", GOLD),
        ("6", "Persist", "SQLite DB", ACCENT_DARK),
        ("7", "Score", "Credibility", RED),
        ("8", "Serve", "Streamlit UI", NAVY),
    ]
    # stage flow row
    box_w = Inches(1.45)
    box_h = Inches(1.4)
    start_x = Inches(0.55)
    y = Inches(1.7)
    gap = Inches(0.07)
    for i, (num, title, desc, color) in enumerate(stages):
        x = start_x + i * (box_w + gap)
        add_rect(s, x, y, box_w, box_h, WHITE).line.color.rgb = \
            RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, box_w, Inches(0.35), color)
        add_text(s, x, y, box_w, Inches(0.35),
                 f"STAGE {num}", size=10, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x, y + Inches(0.4), box_w, Inches(0.5),
                 title, size=14, bold=True, color=NAVY,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x, y + Inches(0.85), box_w, Inches(0.45),
                 desc, size=10, color=GREY,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        # arrow between boxes
        if i < len(stages) - 1:
            ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW,
                                    x + box_w - Inches(0.02),
                                    y + Inches(0.6),
                                    gap + Inches(0.04), Inches(0.25))
            ar.fill.solid(); ar.fill.fore_color.rgb = ACCENT
            ar.line.fill.background()

    # Lower section: two panels (Tech stack, Data flow)
    # Tech stack
    add_rect(s, Inches(0.55), Inches(3.55), Inches(6.1), Inches(3.35), WHITE)\
        .line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
    add_rect(s, Inches(0.55), Inches(3.55), Inches(6.1), Inches(0.12), ACCENT)
    add_text(s, Inches(0.75), Inches(3.7), Inches(5.8), Inches(0.4),
             "Technology Stack", size=16, bold=True, color=NAVY)
    tech_items = [
        "Scraping — requests, BeautifulSoup, Selenium, fake-useragent",
        "ML/NLP — scikit-learn, NLTK, TextBlob, TF-IDF vectorizer",
        "Storage — SQLite (news.db) with normalized schema",
        "Dashboard — Streamlit + Plotly (interactive charts)",
        "Orchestration — Python scheduler + Docker Compose",
    ]
    add_bullets(s, Inches(0.75), Inches(4.15), Inches(5.7), Inches(2.6),
                tech_items, size=12)
    # Data flow
    add_rect(s, Inches(6.85), Inches(3.55), Inches(5.9), Inches(3.35), NAVY)
    add_rect(s, Inches(6.85), Inches(3.55), Inches(5.9), Inches(0.12), GOLD)
    add_text(s, Inches(7.05), Inches(3.7), Inches(5.5), Inches(0.4),
             "Design Principles", size=16, bold=True, color=WHITE)
    flow_items = [
        "Modular: scrapers, model, utils decoupled by interface.",
        "Resilient: rate-limiting, retries, exponential backoff.",
        "Observable: logs at every stage + data-quality reports.",
        "Extensible: add a new source by editing one config file.",
        "Reproducible: requirements.txt, Dockerfile, compose.yml.",
    ]
    add_bullets(s, Inches(7.05), Inches(4.15), Inches(5.5), Inches(2.6),
                flow_items, size=12, color=WHITE, bullet_color=GOLD)
    add_footer(s, 6)

    # ----------- Slide 7: Data Collection Framework -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Web Scraping Framework",
                    "10 news sources · static + dynamic strategies")
    # Table header
    col_x = [Inches(0.55), Inches(2.5), Inches(5.5), Inches(7.8),
             Inches(10.5)]
    col_w = [Inches(1.95), Inches(3.0), Inches(2.3), Inches(2.7),
             Inches(2.3)]
    headers = ["#", "Source", "Category", "Scraper", "Difficulty"]
    hy = Inches(1.45)
    add_rect(s, Inches(0.55), hy, Inches(12.25), Inches(0.45), NAVY)
    for x, w, h in zip(col_x, col_w, headers):
        add_text(s, x, hy, w, Inches(0.45), h,
                 size=12, bold=True, color=WHITE,
                 anchor=MSO_ANCHOR.MIDDLE)
    rows = [
        ("1", "Reuters", "Global", "Static · BS4", "Easy", GREEN),
        ("2", "BBC News", "Global", "Static · BS4", "Easy", GREEN),
        ("3", "The Hindu", "National", "Static · BS4", "Easy", GREEN),
        ("4", "NDTV", "National", "Static · BS4", "Medium", GOLD),
        ("5", "Moneycontrol", "Finance", "Static · BS4", "Medium", GOLD),
        ("6", "TechCrunch", "Technology", "Static · BS4", "Easy", GREEN),
        ("7", "ESPN", "Sports", "Static · BS4", "Easy", GREEN),
        ("8", "Times of India", "General", "Static · BS4", "Medium", GOLD),
        ("9", "CNN", "Global", "Dynamic · Selenium", "Hard", RED),
        ("10", "Bloomberg", "Finance", "Dynamic · Selenium", "Hard", RED),
    ]
    ry = Inches(1.9)
    rh = Inches(0.4)
    for i, row in enumerate(rows):
        bg = WHITE if i % 2 == 0 else RGBColor(0xF0, 0xF4, 0xF9)
        add_rect(s, Inches(0.55), ry + i * rh, Inches(12.25), rh, bg)
        for j, (x, w) in enumerate(zip(col_x, col_w)):
            val = row[j]
            if j == 4:
                # difficulty badge
                bc = row[5]
                badge = add_rect(s, x + Inches(0.1), ry + i * rh + Inches(0.08),
                                 Inches(1.1), Inches(0.25), bc)
                add_text(s, x + Inches(0.1), ry + i * rh + Inches(0.06),
                         Inches(1.1), Inches(0.28),
                         val, size=10, bold=True, color=WHITE,
                         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
            else:
                bold = (j == 1)
                add_text(s, x + Inches(0.05), ry + i * rh, w, rh,
                         val, size=12, bold=bold, color=TEXT,
                         anchor=MSO_ANCHOR.MIDDLE)
    # legend
    add_text(s, Inches(0.55), Inches(6.25), Inches(12), Inches(0.4),
             "Anti-blocking: rotating user-agents, per-domain delays (2–4s), "
             "exponential backoff retries, and headless Chrome for JS-heavy pages.",
             size=12, color=GREY)
    add_footer(s, 7)

    # ----------- Slide 8: ML Model & Training -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Machine Learning Model",
                    "TF-IDF vectorization + classical classifiers")
    # Left: training flow
    add_text(s, Inches(0.55), Inches(1.45), Inches(7.0), Inches(0.4),
             "TRAINING PIPELINE", size=13, bold=True, color=ACCENT_DARK)
    flow = [
        ("Dataset", "5,000 synthetic articles (extendable to Kaggle FakeNews)"),
        ("Preprocessing", "HTML strip → lowercase → stopwords → lemmatization"),
        ("Vectorization", "TF-IDF · 10,000 features · unigram + bigram"),
        ("Model Selection", "Logistic Regression vs Multinomial Naive Bayes"),
        ("Best Model", "Auto-selected by accuracy → persisted to model/saved/"),
    ]
    y = Inches(1.9)
    for i, (t, d) in enumerate(flow):
        add_rect(s, Inches(0.55), y + i * Inches(0.82),
                 Inches(0.45), Inches(0.72), ACCENT)
        add_text(s, Inches(0.55), y + i * Inches(0.82),
                 Inches(0.45), Inches(0.72),
                 str(i + 1), size=20, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s, Inches(1.05), y + i * Inches(0.82),
                 Inches(6.3), Inches(0.72), WHITE).line.color.rgb = \
            RGBColor(0xE3, 0xE8, 0xEF)
        add_text(s, Inches(1.2), y + i * Inches(0.82) + Inches(0.05),
                 Inches(6.0), Inches(0.32),
                 t, size=13, bold=True, color=NAVY)
        add_text(s, Inches(1.2), y + i * Inches(0.82) + Inches(0.36),
                 Inches(6.0), Inches(0.36),
                 d, size=11, color=GREY)
    # Right: results card
    add_rect(s, Inches(7.85), Inches(1.45), Inches(5.0), Inches(5.4), NAVY)
    add_rect(s, Inches(7.85), Inches(1.45), Inches(5.0), Inches(0.12), GREEN)
    add_text(s, Inches(8.05), Inches(1.6), Inches(4.7), Inches(0.4),
             "MODEL ACCURACY", size=13, bold=True, color=GREEN)
    add_text(s, Inches(8.05), Inches(2.05), Inches(4.7), Inches(0.8),
             "98.40%", size=54, bold=True, color=WHITE)
    add_text(s, Inches(8.05), Inches(2.95), Inches(4.7), Inches(0.4),
             "Best model · Logistic Regression",
             size=12, color=RGBColor(0xCF, 0xE8, 0xFF))
    # comparison bars
    add_text(s, Inches(8.05), Inches(3.55), Inches(4.7), Inches(0.3),
             "Logistic Regression", size=11, color=WHITE)
    add_rect(s, Inches(8.05), Inches(3.85), Inches(4.5), Inches(0.25),
             RGBColor(0x1B, 0x3A, 0x66))
    add_rect(s, Inches(8.05), Inches(3.85),
             Inches(4.5 * 0.984), Inches(0.25), GREEN)
    add_text(s, Inches(8.05), Inches(4.15), Inches(4.7), Inches(0.3),
             "98.40 %", size=10, bold=True, color=WHITE)

    add_text(s, Inches(8.05), Inches(4.5), Inches(4.7), Inches(0.3),
             "Naive Bayes", size=11, color=WHITE)
    add_rect(s, Inches(8.05), Inches(4.8), Inches(4.5), Inches(0.25),
             RGBColor(0x1B, 0x3A, 0x66))
    add_rect(s, Inches(8.05), Inches(4.8),
             Inches(4.5 * 0.972), Inches(0.25), GOLD)
    add_text(s, Inches(8.05), Inches(5.1), Inches(4.7), Inches(0.3),
             "97.20 %", size=10, bold=True, color=WHITE)
    add_text(s, Inches(8.05), Inches(5.6), Inches(4.7), Inches(1.2),
             "Inference outputs a label (REAL / FAKE) and confidence "
             "score ∈ [0,1] used downstream by the dashboard and "
             "credibility module.",
             size=11, color=RGBColor(0xCF, 0xE8, 0xFF))
    add_footer(s, 8)

    # ----------- Slide 9: NLP Enrichment & Analytics -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "NLP Enrichment & Analytics",
                    "Going beyond binary classification")
    features = [
        ("Sentiment Analysis",
         "TextBlob polarity scoring labels each article Positive, "
         "Negative, or Neutral — useful for bias analysis.",
         ACCENT),
        ("Suspicious Keywords",
         "Regex-driven flag for clickbait phrases such as "
         "“shocking”, “you won’t believe”, “miracle cure”.",
         GOLD),
        ("Duplicate Detection",
         "TF-IDF cosine similarity groups the same story reported "
         "across multiple sources (threshold ≈ 0.85).",
         ACCENT_DARK),
        ("Source Credibility",
         "Blends domain reputation with historical fake-rate to "
         "produce a 0–100 credibility score per source.",
         GREEN),
    ]
    for i, (t, d, c) in enumerate(features):
        r, q = divmod(i, 2)
        x = Inches(0.55) + q * Inches(6.2)
        y = Inches(1.5) + r * Inches(2.7)
        card = add_rect(s, x, y, Inches(6.0), Inches(2.5), WHITE)
        card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, Inches(6.0), Inches(0.15), c)
        add_text(s, x + Inches(0.3), y + Inches(0.4),
                 Inches(5.4), Inches(0.5),
                 t, size=18, bold=True, color=NAVY)
        add_text(s, x + Inches(0.3), y + Inches(0.95),
                 Inches(5.4), Inches(1.4),
                 d, size=13, color=TEXT)
    add_footer(s, 9)

    # ----------- Slide 10: Dashboard -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Interactive Dashboard",
                    "Streamlit + Plotly for real-time monitoring")
    # Left: mock dashboard preview
    # Frame
    add_rect(s, Inches(0.55), Inches(1.5), Inches(7.5), Inches(5.4),
             RGBColor(0x21, 0x30, 0x55))
    add_rect(s, Inches(0.55), Inches(1.5), Inches(7.5), Inches(0.4), NAVY)
    # window dots
    for i, col in enumerate([RED, GOLD, GREEN]):
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                 Inches(0.75 + i * 0.3), Inches(1.6),
                                 Inches(0.18), Inches(0.18))
        dot.fill.solid(); dot.fill.fore_color.rgb = col
        dot.line.fill.background()
    add_text(s, Inches(2.0), Inches(1.5), Inches(5.5), Inches(0.4),
             "localhost:8501  •  Fake News Dashboard",
             size=10, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    # KPI tiles
    add_stat(s, Inches(0.75), Inches(2.1), Inches(1.7), Inches(1.5),
             "1,248", "Articles Analysed")
    add_stat(s, Inches(2.55), Inches(2.1), Inches(1.7), Inches(1.5),
             "87%", "Predicted Real")
    add_stat(s, Inches(4.35), Inches(2.1), Inches(1.7), Inches(1.5),
             "13%", "Predicted Fake")
    add_stat(s, Inches(6.15), Inches(2.1), Inches(1.7), Inches(1.5),
             "A", "Quality Grade")
    # fake chart area
    add_rect(s, Inches(0.75), Inches(3.8), Inches(7.1), Inches(2.95),
             WHITE)
    add_text(s, Inches(0.95), Inches(3.95), Inches(6.8), Inches(0.4),
             "Prediction Distribution by Source", size=12, bold=True,
             color=NAVY)
    # bars
    bar_data = [("BBC", 0.95, GREEN), ("Reuters", 0.92, GREEN),
                ("Hindu", 0.88, GREEN), ("NDTV", 0.72, GOLD),
                ("CNN", 0.80, ACCENT_DARK), ("TOI", 0.65, GOLD),
                ("Bloomberg", 0.85, ACCENT_DARK)]
    bx = Inches(1.2); by = Inches(4.4); max_w = Inches(5.5)
    for i, (name, val, col) in enumerate(bar_data):
        yy = by + i * Inches(0.3)
        add_text(s, bx - Inches(0.5), yy - Inches(0.02),
                 Inches(0.9), Inches(0.25),
                 name, size=9, color=GREY, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s, bx + Inches(0.4), yy,
                 max_w, Inches(0.2), RGBColor(0xEE, 0xF2, 0xF7))
        add_rect(s, bx + Inches(0.4), yy,
                 Emu(int(max_w * val)), Inches(0.2), col)
        add_text(s, bx + Inches(0.4) + max_w + Inches(0.1),
                 yy - Inches(0.02),
                 Inches(0.8), Inches(0.25),
                 f"{int(val*100)}%", size=9, color=TEXT,
                 anchor=MSO_ANCHOR.MIDDLE)

    # Right: feature list
    feats = [
        "News Feed — live table with labels, confidence & sentiment",
        "Analytics — Plotly pie, histograms, source breakdown",
        "Credibility — ranking leaderboard with visual bars",
        "Data Quality — gauge chart with A–F grade",
        "Filters — source, prediction, sentiment slicers",
        "Auto-refresh every 60 seconds",
    ]
    add_text(s, Inches(8.35), Inches(1.5), Inches(4.5), Inches(0.4),
             "KEY FEATURES", size=13, bold=True, color=ACCENT_DARK)
    add_bullets(s, Inches(8.35), Inches(1.9), Inches(4.5), Inches(5.0),
                feats, size=13, line_spacing=1.3)
    add_footer(s, 10)

    # ----------- Slide 11: Data Quality Framework -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Data Quality Framework",
                    "Four-dimensional automated grading")
    dims = [
        ("Completeness", "30%", "All fields populated (title, text, source, URL).",
         ACCENT, 0.92),
        ("Accuracy", "30%", "Valid URLs, sufficient text length, meaningful titles.",
         GREEN, 0.88),
        ("Consistency", "25%", "No duplicate URLs, valid labels, confidence ∈ [0,1].",
         GOLD, 0.83),
        ("Freshness", "15%", "Recency of the scraped articles.",
         ACCENT_DARK, 0.78),
    ]
    for i, (name, w, d, c, v) in enumerate(dims):
        x = Inches(0.55) + i * Inches(3.1)
        y = Inches(1.5)
        # card
        card = add_rect(s, x, y, Inches(3.0), Inches(3.5), WHITE)
        card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, Inches(3.0), Inches(0.15), c)
        # circle progress (approx)
        circ_bg = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                     x + Inches(0.8), y + Inches(0.5),
                                     Inches(1.4), Inches(1.4))
        circ_bg.fill.solid(); circ_bg.fill.fore_color.rgb = \
            RGBColor(0xEE, 0xF2, 0xF7)
        circ_bg.line.fill.background()
        circ_fg = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                     x + Inches(0.95), y + Inches(0.65),
                                     Inches(1.1), Inches(1.1))
        circ_fg.fill.solid(); circ_fg.fill.fore_color.rgb = c
        circ_fg.line.fill.background()
        add_text(s, x + Inches(0.8), y + Inches(0.5),
                 Inches(1.4), Inches(1.4),
                 w, size=20, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x, y + Inches(2.05), Inches(3.0), Inches(0.4),
                 name, size=16, bold=True, color=NAVY,
                 align=PP_ALIGN.CENTER)
        add_text(s, x + Inches(0.2), y + Inches(2.5),
                 Inches(2.6), Inches(1.0),
                 d, size=11, color=TEXT, align=PP_ALIGN.CENTER)
    # grading scale
    add_rect(s, Inches(0.55), Inches(5.3), Inches(12.25), Inches(1.5), NAVY)
    add_text(s, Inches(0.8), Inches(5.45), Inches(12), Inches(0.4),
             "GRADING SCALE",
             size=13, bold=True, color=ACCENT)
    grades = [("A", "90+", GREEN), ("B", "75–89", ACCENT),
              ("C", "60–74", GOLD), ("D", "40–59", RED),
              ("F", "< 40", RGBColor(0x99, 0x2A, 0x2A))]
    for i, (g, r, col) in enumerate(grades):
        x = Inches(0.8 + i * 2.4)
        add_rect(s, x, Inches(5.95), Inches(0.6), Inches(0.6), col)
        add_text(s, x, Inches(5.95), Inches(0.6), Inches(0.6),
                 g, size=20, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x + Inches(0.75), Inches(5.95),
                 Inches(1.5), Inches(0.6),
                 r, size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    add_footer(s, 11)

    # ----------- Slide 12: Scraping Challenges & Solutions -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Scraping Challenges & Solutions",
                    "Production-grade resilience strategies")
    pairs = [
        ("CAPTCHA Protection",
         "User-agent rotation + request delays + realistic headers."),
        ("Rate Limiting",
         "Per-domain delay (2–4s) with exponential backoff retries."),
        ("Dynamic JS Loading",
         "Selenium headless Chrome with scroll-based lazy loading."),
        ("Cloudflare Blocking",
         "fake-useragent rotation, natural headers, randomized timing."),
        ("Paywalls / Login Walls",
         "Restrict scraping to public landing pages only."),
        ("Anti-bot Detection",
         "--disable-blink-features=AutomationControlled + jitter."),
        ("Page Structure Drift",
         "CSS selectors centralized in config.py for one-line updates."),
        ("Storage Concurrency",
         "SQLite WAL mode + upsert-on-URL for idempotency."),
    ]
    for i, (ch, sol) in enumerate(pairs):
        r, q = divmod(i, 2)
        x = Inches(0.55) + q * Inches(6.2)
        y = Inches(1.5) + r * Inches(1.32)
        card = add_rect(s, x, y, Inches(6.0), Inches(1.2), WHITE)
        card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, Inches(0.15), Inches(1.2), ACCENT)
        add_text(s, x + Inches(0.3), y + Inches(0.1),
                 Inches(5.6), Inches(0.4),
                 ch, size=14, bold=True, color=NAVY)
        add_text(s, x + Inches(0.3), y + Inches(0.5),
                 Inches(5.6), Inches(0.7),
                 sol, size=11, color=TEXT)
    add_footer(s, 12)

    # ----------- Slide 13: Results & Demo Highlights -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Results & Demo Highlights",
                    "What the pipeline delivers in practice")
    # big stat row
    stat_defs = [
        ("10", "News Sources", ACCENT),
        ("98.4%", "Best Accuracy", GREEN),
        ("8", "Pipeline Stages", GOLD),
        ("A", "Data Quality Grade", ACCENT_DARK),
    ]
    for i, (n, l, col) in enumerate(stat_defs):
        x = Inches(0.55) + i * Inches(3.1)
        add_rect(s, x, Inches(1.5), Inches(3.0), Inches(1.6), NAVY)
        add_rect(s, x, Inches(1.5), Inches(3.0), Inches(0.1), col)
        add_text(s, x, Inches(1.65), Inches(3.0), Inches(0.9),
                 n, size=40, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(s, x, Inches(2.6), Inches(3.0), Inches(0.4),
                 l, size=12, color=RGBColor(0xCF, 0xE8, 0xFF),
                 align=PP_ALIGN.CENTER)
    # Bottom: key findings
    add_text(s, Inches(0.55), Inches(3.4), Inches(12), Inches(0.4),
             "KEY OBSERVATIONS", size=13, bold=True, color=ACCENT_DARK)
    findings = [
        "Logistic Regression outperforms Naive Bayes on TF-IDF features by ~1.2%.",
        "Dynamic sites (CNN, Bloomberg) need ~3× more scrape time than static sites.",
        "Duplicate detection eliminates ~14% of articles as cross-source reposts.",
        "Credibility scores correlate strongly with model-predicted fake-rate per source.",
        "Dashboard refresh at 60s keeps latency acceptable for live monitoring.",
    ]
    add_bullets(s, Inches(0.55), Inches(3.85), Inches(12.25), Inches(3.0),
                findings, size=14, line_spacing=1.3)
    add_footer(s, 13)

    # ----------- Slide 14: Future Work -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, LIGHT)
    add_header_band(s, "Future Work & Enhancements",
                    "Roadmap for scaling and research extension")
    roadmap = [
        ("Deep Learning Models",
         "Fine-tune BERT / DistilBERT for contextual fake news classification.",
         ACCENT),
        ("Multilingual Support",
         "Extend to Hindi, Bengali, Spanish for non-English misinformation.",
         GREEN),
        ("Image & Video Verification",
         "Add reverse-image search and deepfake detection modules.",
         GOLD),
        ("Graph-based Source Trust",
         "Model source-article-user graphs with GNNs for propagation analysis.",
         ACCENT_DARK),
        ("Cloud Deployment",
         "Migrate to AWS (ECS + RDS) with CI/CD and horizontal scrape workers.",
         RED),
        ("Public API",
         "Expose REST endpoints for third-party integrations & browser extension.",
         NAVY),
    ]
    for i, (t, d, c) in enumerate(roadmap):
        r, q = divmod(i, 3)
        x = Inches(0.55) + q * Inches(4.15)
        y = Inches(1.5) + r * Inches(2.75)
        card = add_rect(s, x, y, Inches(4.0), Inches(2.55), WHITE)
        card.line.color.rgb = RGBColor(0xE3, 0xE8, 0xEF)
        add_rect(s, x, y, Inches(4.0), Inches(0.12), c)
        # number
        add_text(s, x + Inches(0.3), y + Inches(0.3),
                 Inches(3.4), Inches(0.4),
                 f"0{i + 1}", size=22, bold=True, color=c)
        add_text(s, x + Inches(0.3), y + Inches(0.85),
                 Inches(3.4), Inches(0.5),
                 t, size=15, bold=True, color=NAVY)
        add_text(s, x + Inches(0.3), y + Inches(1.35),
                 Inches(3.4), Inches(1.1),
                 d, size=11, color=TEXT)
    add_footer(s, 14)

    # ----------- Slide 15: Thank You -----------
    s = prs.slides.add_slide(blank)
    set_slide_bg(s, NAVY)
    # decorative triangle
    tri = s.shapes.add_shape(MSO_SHAPE.RIGHT_TRIANGLE, Inches(0),
                             Inches(0), Inches(4.5), Inches(7.5))
    tri.fill.solid(); tri.fill.fore_color.rgb = ACCENT_DARK
    tri.line.fill.background()
    # accent stripe
    add_rect(s, Inches(5.0), Inches(2.0), Inches(0.15), Inches(3.3), ACCENT)
    # Big text
    add_text(s, Inches(5.3), Inches(1.9), Inches(8), Inches(1.2),
             "Thank You", size=80, bold=True, color=WHITE)
    add_text(s, Inches(5.3), Inches(3.1), Inches(8), Inches(0.6),
             "Questions & Discussion", size=22, color=ACCENT)
    # divider
    add_rect(s, Inches(5.3), Inches(3.9), Inches(5), Inches(0.03), WHITE)
    # Author
    add_text(s, Inches(5.3), Inches(4.1), Inches(8), Inches(0.4),
             "PRESENTED BY", size=11, bold=True, color=ACCENT)
    add_text(s, Inches(5.3), Inches(4.4), Inches(8), Inches(0.5),
             "Satyam Yadav", size=24, bold=True, color=WHITE)
    add_text(s, Inches(5.3), Inches(4.9), Inches(8), Inches(0.4),
             "Roll No: 22CD3025", size=14,
             color=RGBColor(0xCF, 0xE8, 0xFF))
    add_text(s, Inches(5.3), Inches(5.3), Inches(8), Inches(0.4),
             "aifluxx.ai@gmail.com", size=12,
             color=RGBColor(0xCF, 0xE8, 0xFF))
    # Guide
    add_text(s, Inches(5.3), Inches(5.9), Inches(8), Inches(0.4),
             "UNDER THE GUIDANCE OF", size=11, bold=True, color=ACCENT)
    add_text(s, Inches(5.3), Inches(6.2), Inches(8), Inches(0.5),
             "Prof. Pallabi Saikia", size=20, bold=True, color=WHITE)
    # footer
    add_rect(s, 0, Inches(7.18), SLIDE_W, Inches(0.32),
             RGBColor(0x07, 0x14, 0x28))
    add_text(s, Inches(0.5), Inches(7.18), Inches(12), Inches(0.32),
             "Department of Computer Science & Engineering",
             size=11, color=WHITE, anchor=MSO_ANCHOR.MIDDLE,
             align=PP_ALIGN.CENTER)

    out = "FakeNewsDetection.pptx"
    prs.save(out)
    print(f"✓ Saved: {out}  (slides: {len(prs.slides)})")


if __name__ == "__main__":
    build()
