"""
Scrapers package for Fake News Detection system.
Contains static (BeautifulSoup) and dynamic (Selenium) web scrapers.
"""

from scrapers.static_scraper import StaticScraper
from scrapers.dynamic_scraper import DynamicScraper
from scrapers.config import SITE_CONFIGS
