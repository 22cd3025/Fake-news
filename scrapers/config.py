"""
Scraper Configuration for Fake News Detection.
Defines CSS selectors and settings for each target news website.
"""

# Configuration for 10 news websites across different categories
SITE_CONFIGS = {
    # ===== STATIC SITES (requests + BeautifulSoup) =====

    'reuters': {
        'name': 'Reuters',
        'url': 'https://www.reuters.com/world/',
        'type': 'static',
        'category': 'global',
        'selectors': {
            'article_links': 'a[data-testid="Heading"]',
            'title': 'h1',
            'text': 'div[data-testid="paragraph-0"], div.article-body__content p',
            'author': 'a[data-testid="AuthorName"]',
            'date': 'time',
        },
        'base_url': 'https://www.reuters.com',
    },

    'bbc': {
        'name': 'BBC News',
        'url': 'https://www.bbc.com/news',
        'type': 'static',
        'category': 'global',
        'selectors': {
            'article_links': 'a[data-testid="internal-link"]',
            'title': 'h1',
            'text': 'article p',
            'author': 'span[data-testid="byline-name"]',
            'date': 'time',
        },
        'base_url': 'https://www.bbc.com',
    },

    'the_hindu': {
        'name': 'The Hindu',
        'url': 'https://www.thehindu.com/news/',
        'type': 'static',
        'category': 'national',
        'selectors': {
            'article_links': 'a.story-card-news',
            'title': 'h1.title',
            'text': 'div.articlebodycontent p',
            'author': 'a.auth-nm',
            'date': 'span.publish-time',
        },
        'base_url': 'https://www.thehindu.com',
    },

    'ndtv': {
        'name': 'NDTV',
        'url': 'https://www.ndtv.com/latest',
        'type': 'static',
        'category': 'national',
        'selectors': {
            'article_links': 'div.news_Ede a',
            'title': 'h1.sp-ttl',
            'text': 'div.sp-cn p',
            'author': 'span.pst-by_lnk',
            'date': 'span.pst-by_dt',
        },
        'base_url': 'https://www.ndtv.com',
    },

    'moneycontrol': {
        'name': 'Moneycontrol',
        'url': 'https://www.moneycontrol.com/news/',
        'type': 'static',
        'category': 'finance',
        'selectors': {
            'article_links': 'li.clearfix a',
            'title': 'h1',
            'text': 'div.content_wrapper p',
            'author': 'span.article_author a',
            'date': 'div.article_schedule span',
        },
        'base_url': 'https://www.moneycontrol.com',
    },

    'techcrunch': {
        'name': 'TechCrunch',
        'url': 'https://techcrunch.com/',
        'type': 'static',
        'category': 'technology',
        'selectors': {
            'article_links': 'a.loop-card__title-link',
            'title': 'h1',
            'text': 'div.entry-content p',
            'author': 'a[rel="author"]',
            'date': 'time',
        },
        'base_url': 'https://techcrunch.com',
    },

    'espn': {
        'name': 'ESPN',
        'url': 'https://www.espn.com/',
        'type': 'static',
        'category': 'sports',
        'selectors': {
            'article_links': 'a.contentItem__padding',
            'title': 'header h1',
            'text': 'div.article-body p',
            'author': 'div.author span',
            'date': 'span.timestamp',
        },
        'base_url': 'https://www.espn.com',
    },

    'times_of_india': {
        'name': 'Times of India',
        'url': 'https://timesofindia.indiatimes.com/',
        'type': 'static',
        'category': 'general',
        'selectors': {
            'article_links': 'a.VeCge',
            'title': 'h1',
            'text': 'div._s30J p',
            'author': 'div.byline a',
            'date': 'div.byline span',
        },
        'base_url': 'https://timesofindia.indiatimes.com',
    },

    # ===== DYNAMIC SITES (Selenium) =====

    'cnn': {
        'name': 'CNN',
        'url': 'https://edition.cnn.com/world',
        'type': 'dynamic',
        'category': 'global',
        'selectors': {
            'article_links': 'a.container__link',
            'title': 'h1',
            'text': 'div.article__content p',
            'author': 'span.byline__name',
            'date': 'div.timestamp',
        },
        'base_url': 'https://edition.cnn.com',
    },

    'bloomberg': {
        'name': 'Bloomberg',
        'url': 'https://www.bloomberg.com/markets',
        'type': 'dynamic',
        'category': 'finance',
        'selectors': {
            'article_links': 'a[data-component="headline"]',
            'title': 'h1',
            'text': 'div.body-content p',
            'author': 'div.author-info span',
            'date': 'time',
        },
        'base_url': 'https://www.bloomberg.com',
    },
}

# Rate limiting settings per domain (seconds between requests)
RATE_LIMITS = {
    'reuters.com': 3,
    'bbc.com': 2,
    'thehindu.com': 2,
    'ndtv.com': 2,
    'moneycontrol.com': 3,
    'techcrunch.com': 2,
    'espn.com': 2,
    'timesofindia.indiatimes.com': 2,
    'cnn.com': 3,
    'bloomberg.com': 4,
}

# Default settings
DEFAULT_SETTINGS = {
    'max_articles_per_site': 15,
    'request_timeout': 15,
    'retry_attempts': 3,
    'min_text_length': 100,
    'headless_browser': True,
}
