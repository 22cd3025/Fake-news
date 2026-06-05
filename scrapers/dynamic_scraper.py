"""
Dynamic Scraper for Fake News Detection.
Uses Selenium WebDriver for JavaScript-rendered news websites (CNN, Bloomberg, etc.).

Handles:
- Headless Chrome browser automation
- JavaScript page rendering
- Scroll-based lazy loading
- Dynamic content waits
"""

import time
from bs4 import BeautifulSoup
from urllib.parse import urljoin

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

from scrapers.base_scraper import BaseScraper
from scrapers.config import DEFAULT_SETTINGS


class DynamicScraper(BaseScraper):
    """
    Scraper for dynamic/JS-heavy websites using Selenium.
    
    Features:
    - Headless Chrome automation
    - Automatic ChromeDriver management
    - Page scroll for lazy-loaded content
    - Explicit waits for element loading
    - Graceful fallback if Selenium not installed
    
    Usage:
        scraper = DynamicScraper()
        articles = scraper.scrape_site(SITE_CONFIGS['cnn'])
        scraper.close()  # Clean up browser
    """

    def __init__(self):
        super().__init__()
        self.driver = None

        if not SELENIUM_AVAILABLE:
            self.logger.warning(
                "Selenium not installed. Dynamic scraping disabled. "
                "Install with: pip install selenium webdriver-manager"
            )

    def _init_driver(self):
        """Initialize headless Chrome WebDriver."""
        if not SELENIUM_AVAILABLE:
            return None

        if self.driver is not None:
            return self.driver

        try:
            chrome_options = Options()

            if DEFAULT_SETTINGS.get('headless_browser', True):
                chrome_options.add_argument('--headless=new')

            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')

            # Add a realistic user agent
            headers = self.get_headers()
            chrome_options.add_argument(f"--user-agent={headers['User-Agent']}")

            # Suppress logging
            chrome_options.add_argument('--log-level=3')
            chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(DEFAULT_SETTINGS['request_timeout'] * 2)

            self.logger.info("Chrome WebDriver initialized successfully")
            return self.driver

        except Exception as e:
            self.logger.error(f"Failed to initialize Chrome WebDriver: {e}")
            self.logger.info("Tip: Make sure Google Chrome is installed on your system")
            return None

    def fetch_page(self, url: str) -> BeautifulSoup:
        """
        Fetch a dynamic page using Selenium and return parsed BeautifulSoup.
        
        Steps:
        1. Navigate to URL
        2. Wait for page to load
        3. Scroll to trigger lazy loading
        4. Extract rendered HTML
        5. Parse with BeautifulSoup
        """
        driver = self._init_driver()
        if driver is None:
            raise RuntimeError("WebDriver not available")

        try:
            driver.get(url)

            # Wait for body to be present
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )

            # Scroll down to load lazy content
            self._scroll_page(driver, scroll_count=3)

            # Small wait for final rendering
            time.sleep(2)

            # Get rendered HTML
            page_source = driver.page_source
            soup = BeautifulSoup(page_source, 'lxml')
            return soup

        except Exception as e:
            self.logger.warning(f"Error fetching dynamic page {url}: {e}")
            raise

    def _scroll_page(self, driver, scroll_count: int = 3, delay: float = 1.5):
        """
        Scroll the page to trigger lazy-loaded content.
        
        Args:
            driver: Selenium WebDriver instance
            scroll_count: Number of scrolls to perform
            delay: Seconds to wait between scrolls
        """
        for i in range(scroll_count):
            driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight * {});".format(
                    (i + 1) / scroll_count
                )
            )
            time.sleep(delay)

    def parse_article_links(self, soup: BeautifulSoup, config: dict) -> list:
        """Extract article URLs from a dynamically loaded listing page."""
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

                if self._is_article_url(href):
                    links.append(href)

        except Exception as e:
            self.logger.warning(f"Error parsing dynamic article links: {e}")

        # Deduplicate
        seen = set()
        unique_links = []
        for link in links:
            if link not in seen:
                seen.add(link)
                unique_links.append(link)

        return unique_links

    def parse_article(self, soup: BeautifulSoup, config: dict, url: str) -> dict:
        """Parse a dynamically rendered article page."""
        selectors = config.get('selectors', {})
        source_name = config.get('name', 'Unknown')

        try:
            title = self._extract_text(soup, selectors.get('title', 'h1'))
            text = self._extract_body_text(soup, selectors.get('text', 'article p'))
            author = self._extract_text(soup, selectors.get('author', ''))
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
            self.logger.warning(f"Error parsing dynamic article {url}: {e}")
            return None

    def _extract_text(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract text from first matching element."""
        if not selector:
            return ''
        try:
            elem = soup.select_one(selector)
            return elem.get_text(strip=True) if elem else ''
        except Exception:
            return ''

    def _extract_body_text(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract and concatenate text from all matching elements."""
        if not selector:
            return ''
        try:
            elements = soup.select(selector)
            paragraphs = [e.get_text(strip=True) for e in elements if e.get_text(strip=True)]
            return ' '.join(paragraphs)
        except Exception:
            return ''

    def _extract_date(self, soup: BeautifulSoup, selector: str) -> str:
        """Extract date from element."""
        if not selector:
            return ''
        try:
            elem = soup.select_one(selector)
            if elem:
                dt = elem.get('datetime', '')
                if dt:
                    return dt
                return elem.get_text(strip=True)
            return ''
        except Exception:
            return ''

    @staticmethod
    def _is_article_url(url: str) -> bool:
        """Filter out non-article URLs."""
        exclude_patterns = [
            '/video/', '/videos/', '/gallery/', '/photos/',
            '/tag/', '/category/', '/author/', '/search/',
            '/login/', '/register/', '/live/', '/tv/',
            '.jpg', '.png', '.gif', '.mp4', '.pdf',
        ]
        url_lower = url.lower()
        return not any(pattern in url_lower for pattern in exclude_patterns)

    def close(self):
        """Close the Selenium WebDriver and free resources."""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("WebDriver closed successfully")
            except Exception as e:
                self.logger.warning(f"Error closing WebDriver: {e}")
            finally:
                self.driver = None

    def __del__(self):
        """Ensure WebDriver is closed on garbage collection."""
        self.close()
