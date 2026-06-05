"""
Static Scraper for Fake News Detection.
Uses requests + BeautifulSoup for scraping static/server-rendered news websites.
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from scrapers.base_scraper import BaseScraper
from scrapers.config import DEFAULT_SETTINGS


class StaticScraper(BaseScraper):
    """
    Scraper for static websites using requests + BeautifulSoup.
    
    Handles:
    - Standard HTTP requests with custom headers
    - HTML parsing with BeautifulSoup
    - Relative URL resolution
    - Graceful error handling
    
    Usage:
        scraper = StaticScraper()
        articles = scraper.scrape_site(SITE_CONFIGS['reuters'])
    """

    def __init__(self):
        super().__init__()
        self.session = requests.Session()

    def fetch_page(self, url: str) -> BeautifulSoup:
        """
        Fetch a page and return parsed BeautifulSoup object.
        
        Handles:
        - Custom headers with rotating user agents
        - Request timeouts
        - HTTP error codes
        
        Args:
            url: Page URL to fetch
            
        Returns:
            BeautifulSoup object or None on failure
        """
        try:
            headers = self.get_headers()
            response = self.session.get(
                url,
                headers=headers,
                timeout=DEFAULT_SETTINGS['request_timeout'],
                allow_redirects=True
            )
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'lxml')
            return soup

        except requests.exceptions.Timeout:
            self.logger.warning(f"Timeout fetching {url}")
            raise
        except requests.exceptions.HTTPError as e:
            self.logger.warning(f"HTTP error {e.response.status_code} for {url}")
            raise
        except requests.exceptions.ConnectionError:
            self.logger.warning(f"Connection error for {url}")
            raise
        except Exception as e:
            self.logger.warning(f"Error fetching {url}: {e}")
            raise

    def parse_article_links(self, soup: BeautifulSoup, config: dict) -> list:
        """
        Extract article URLs from a listing/index page.
        
        Args:
            soup: Parsed BeautifulSoup of the listing page
            config: Site configuration dict
            
        Returns:
            List of absolute article URLs
        """
        links = []
        selector = config['selectors'].get('article_links', 'a')
        base_url = config.get('base_url', '')

        try:
            elements = soup.select(selector)

            for elem in elements:
                href = elem.get('href', '')
                if not href or href == '#':
                    continue

                # Convert relative URLs to absolute
                if href.startswith('/'):
                    href = urljoin(base_url, href)
                elif not href.startswith('http'):
                    href = urljoin(base_url, href)

                # Filter: only keep article-like URLs
                if self._is_article_url(href):
                    links.append(href)

        except Exception as e:
            self.logger.warning(f"Error parsing article links: {e}")

        # Remove duplicates while preserving order
        seen = set()
        unique_links = []
        for link in links:
            if link not in seen:
                seen.add(link)
                unique_links.append(link)

        return unique_links

    def parse_article(self, soup: BeautifulSoup, config: dict, url: str) -> dict:
        """
        Parse a single article page and extract structured data.
        
        Args:
            soup: Parsed BeautifulSoup of the article page
            config: Site configuration dict
            url: The article URL
            
        Returns:
            Article dict with title, text, author, date, source, url
        """
        selectors = config.get('selectors', {})
        source_name = config.get('name', 'Unknown')

        try:
            # Extract title
            title = self._extract_text(soup, selectors.get('title', 'h1'))

            # Extract article body text
            text = self._extract_body_text(soup, selectors.get('text', 'article p'))

            # Extract author
            author = self._extract_text(soup, selectors.get('author', ''))

            # Extract date
            date = self._extract_date(soup, selectors.get('date', 'time'))

            return self.create_article_dict(
                title=title,
                text=text,
                author=author,
                date=date,
                source=source_name,
                url=url
            )

        except Exception as e:
            self.logger.warning(f"Error parsing article {url}: {e}")
            return None

    def _extract_text(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract text from the first matching element."""
        if not selector:
            return ''
        try:
            elem = soup.select_one(selector)
            return elem.get_text(strip=True) if elem else ''
        except Exception:
            return ''

    def _extract_body_text(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract and join text from all matching paragraph elements."""
        if not selector:
            return ''
        try:
            elements = soup.select(selector)
            paragraphs = [elem.get_text(strip=True) for elem in elements if elem.get_text(strip=True)]
            return ' '.join(paragraphs)
        except Exception:
            return ''

    def _extract_date(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract date, trying datetime attribute first, then text content."""
        if not selector:
            return ''
        try:
            elem = soup.select_one(selector)
            if elem:
                # Try datetime attribute first (common in <time> tags)
                dt = elem.get('datetime', '')
                if dt:
                    return dt
                return elem.get_text(strip=True)
            return ''
        except Exception:
            return ''

    @staticmethod
    def _is_article_url(url: str) -> bool:
        """
        Heuristic to filter out non-article URLs (videos, images, categories).
        """
        exclude_patterns = [
            '/video/', '/videos/', '/gallery/', '/photos/',
            '/tag/', '/tags/', '/category/', '/categories/',
            '/author/', '/search/', '/login/', '/register/',
            '.jpg', '.png', '.gif', '.mp4', '.pdf',
            'javascript:', 'mailto:', '#',
            '/live/', '/tv/',
        ]
        url_lower = url.lower()
        return not any(pattern in url_lower for pattern in exclude_patterns)
