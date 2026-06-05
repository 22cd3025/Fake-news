"""
Base Scraper for Fake News Detection.
Abstract base class with common scraping logic: rate limiting, retries, user-agent rotation.
"""

import time
import random
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from fake_useragent import UserAgent
from scrapers.config import RATE_LIMITS, DEFAULT_SETTINGS

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    
    Provides:
    - User-agent rotation to avoid blocking
    - Rate limiting per domain
    - Retry logic with exponential backoff
    - Common extraction interface
    
    Subclasses must implement:
    - fetch_page(url) -> page content
    - parse_article_links(content, config) -> list of URLs
    - parse_article(content, config) -> article dict
    """

    def __init__(self):
        try:
            self.ua = UserAgent()
        except Exception:
            self.ua = None
        self.logger = logging.getLogger(self.__class__.__name__)
        self.last_request_time = {}  # domain -> timestamp

    def get_headers(self) -> dict:
        """Generate request headers with a random user agent."""
        user_agent = self.ua.random if self.ua else (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
            '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        return {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }

    def rate_limit(self, domain: str):
        """
        Enforce rate limiting per domain.
        Sleeps if the time since the last request is less than the limit.
        """
        limit = RATE_LIMITS.get(domain, 2)
        last_time = self.last_request_time.get(domain, 0)
        elapsed = time.time() - last_time

        if elapsed < limit:
            sleep_time = limit - elapsed + random.uniform(0.5, 1.5)
            self.logger.debug(f"Rate limiting: sleeping {sleep_time:.1f}s for {domain}")
            time.sleep(sleep_time)

        self.last_request_time[domain] = time.time()

    def retry_with_backoff(self, func, *args, max_retries=None, **kwargs):
        """
        Execute a function with exponential backoff retry logic.
        
        Args:
            func: The function to call
            max_retries: Number of retry attempts
            
        Returns:
            Result of the function call, or None if all retries fail
        """
        if max_retries is None:
            max_retries = DEFAULT_SETTINGS['retry_attempts']

        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                wait_time = (2 ** attempt) + random.uniform(0, 1)
                self.logger.warning(
                    f"Attempt {attempt + 1}/{max_retries} failed: {e}. "
                    f"Retrying in {wait_time:.1f}s..."
                )
                if attempt < max_retries - 1:
                    time.sleep(wait_time)

        self.logger.error(f"All {max_retries} attempts failed for {func.__name__}")
        return None

    def extract_domain(self, url: str) -> str:
        """Extract domain from URL for rate limiting."""
        from urllib.parse import urlparse
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.replace('www.', '')
            return domain
        except Exception:
            return 'unknown'

    def create_article_dict(
        self, title: str, text: str, author: str,
        date: str, source: str, url: str
    ) -> dict:
        """
        Create a standardized article dictionary.
        
        Returns:
            dict with all article fields + scraped_at timestamp
        """
        return {
            'title': (title or '').strip(),
            'text': (text or '').strip(),
            'author': (author or '').strip(),
            'date': (date or '').strip(),
            'source': source,
            'url': url,
            'scraped_at': datetime.now().isoformat(),
        }

    @abstractmethod
    def fetch_page(self, url: str):
        """Fetch page content from a URL. Returns page content or None."""
        pass

    @abstractmethod
    def parse_article_links(self, content, config: dict) -> list:
        """Extract article URLs from a listing page. Returns list of URLs."""
        pass

    @abstractmethod
    def parse_article(self, content, config: dict, url: str) -> dict:
        """Parse a single article page. Returns article dict."""
        pass

    def scrape_site(self, config: dict) -> list:
        """
        Main scraping method for a single site.
        
        Steps:
        1. Fetch the listing page
        2. Extract article links
        3. Fetch & parse each article
        4. Return list of article dicts
        
        Args:
            config: Site configuration dict from config.py
            
        Returns:
            List of article dicts
        """
        site_name = config.get('name', 'Unknown')
        url = config.get('url', '')
        max_articles = DEFAULT_SETTINGS['max_articles_per_site']

        self.logger.info(f"Scraping {site_name} ({url})...")

        # Step 1: Fetch listing page
        domain = self.extract_domain(url)
        self.rate_limit(domain)
        content = self.retry_with_backoff(self.fetch_page, url)

        if content is None:
            self.logger.error(f"Failed to fetch listing page for {site_name}")
            return []

        # Step 2: Extract article links
        links = self.parse_article_links(content, config)
        self.logger.info(f"Found {len(links)} article links on {site_name}")

        if not links:
            return []

        # Limit number of articles
        links = links[:max_articles]

        # Step 3: Fetch and parse each article
        articles = []
        for link_url in links:
            self.rate_limit(domain)
            article_content = self.retry_with_backoff(self.fetch_page, link_url)

            if article_content is None:
                continue

            article = self.parse_article(article_content, config, link_url)
            if article and article.get('title') and len(article.get('text', '')) >= DEFAULT_SETTINGS['min_text_length']:
                articles.append(article)
                self.logger.info(f"  ✓ Scraped: {article['title'][:60]}...")

        self.logger.info(f"Successfully scraped {len(articles)} articles from {site_name}")
        return articles
