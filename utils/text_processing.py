"""
Text Processing Utilities for Fake News Detection.
Handles cleaning, normalization, tokenization, and vectorization of news text.
"""

import re
import ssl
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Fix SSL certificate issue on macOS
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

# Download required NLTK data (only on first run)
for resource in ['punkt', 'punkt_tab', 'stopwords', 'wordnet']:
    try:
        nltk.data.find(f'tokenizers/{resource}' if 'punkt' in resource else f'corpora/{resource}')
    except LookupError:
        nltk.download(resource, quiet=True)


class TextProcessor:
    """
    Comprehensive text processing pipeline for news articles.
    
    Usage:
        processor = TextProcessor()
        cleaned = processor.clean("Some <b>HTML</b> news text!!!")
        tokens = processor.tokenize(cleaned)
    """

    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        self.lemmatizer = WordNetLemmatizer()
        # Suspicious keywords commonly found in fake news
        self.suspicious_keywords = [
            'shocking', 'unbelievable', 'you won\'t believe', 'secret',
            'conspiracy', 'they don\'t want you to know', 'exposed',
            'bombshell', 'breaking', 'urgent', 'hoax', 'cover-up',
            'wake up', 'mainstream media won\'t tell you', 'banned',
            'censored', 'miracle', 'cure', 'deadly', 'alert',
            'anonymous sources', 'insiders say', 'whistleblower reveals'
        ]

    def remove_html_tags(self, text: str) -> str:
        """Strip all HTML/XML tags from text."""
        if not text:
            return ""
        clean = re.compile(r'<.*?>')
        return re.sub(clean, ' ', text)

    def remove_special_characters(self, text: str) -> str:
        """Remove special characters, keeping only letters, numbers, spaces."""
        if not text:
            return ""
        text = re.sub(r'[^a-zA-Z0-9\s.,!?\'"-]', ' ', text)
        text = re.sub(r'\s+', ' ', text)  # collapse multiple spaces
        return text.strip()

    def remove_urls(self, text: str) -> str:
        """Remove any URLs from text."""
        if not text:
            return ""
        return re.sub(r'http\S+|www\.\S+', '', text)

    def normalize(self, text: str) -> str:
        """Lowercase and strip whitespace."""
        if not text:
            return ""
        return text.lower().strip()

    def remove_stopwords(self, text: str) -> str:
        """Remove English stopwords from text."""
        if not text:
            return ""
        words = text.split()
        filtered = [w for w in words if w.lower() not in self.stop_words]
        return ' '.join(filtered)

    def tokenize(self, text: str) -> list:
        """Tokenize text into words."""
        if not text:
            return []
        try:
            return word_tokenize(text)
        except Exception:
            return text.split()

    def lemmatize(self, tokens: list) -> list:
        """Lemmatize a list of tokens."""
        return [self.lemmatizer.lemmatize(token) for token in tokens]

    def clean(self, text: str) -> str:
        """
        Full cleaning pipeline:
        1. Remove HTML tags
        2. Remove URLs
        3. Remove special characters
        4. Normalize (lowercase)
        """
        if not text:
            return ""
        text = self.remove_html_tags(text)
        text = self.remove_urls(text)
        text = self.remove_special_characters(text)
        text = self.normalize(text)
        return text

    def process(self, text: str) -> str:
        """
        Full processing pipeline for ML:
        clean → remove stopwords → tokenize → lemmatize → rejoin
        """
        if not text:
            return ""
        text = self.clean(text)
        text = self.remove_stopwords(text)
        tokens = self.tokenize(text)
        tokens = self.lemmatize(tokens)
        return ' '.join(tokens)

    def find_suspicious_keywords(self, text: str) -> list:
        """
        Detect suspicious/clickbait keywords in the text.
        Returns list of matched suspicious phrases.
        """
        if not text:
            return []
        text_lower = text.lower()
        found = []
        for keyword in self.suspicious_keywords:
            if keyword in text_lower:
                found.append(keyword)
        return found

    def get_word_count(self, text: str) -> int:
        """Return word count of text."""
        if not text:
            return 0
        return len(text.split())

    def get_char_count(self, text: str) -> int:
        """Return character count of text (excluding spaces)."""
        if not text:
            return 0
        return len(text.replace(' ', ''))
