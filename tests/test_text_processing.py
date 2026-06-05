"""Unit tests for text_processing module."""
import pytest
from utils.text_processing import TextProcessor


@pytest.fixture
def processor():
    return TextProcessor()


class TestTextCleaning:
    def test_remove_html_tags(self, processor):
        assert processor.remove_html_tags("<b>Hello</b> <i>World</i>") == " Hello   World "
    
    def test_remove_html_empty(self, processor):
        assert processor.remove_html_tags("") == ""
        assert processor.remove_html_tags(None) == ""
    
    def test_remove_urls(self, processor):
        text = "Visit https://example.com for news and www.test.org"
        result = processor.remove_urls(text)
        assert "https://" not in result
        assert "www." not in result
    
    def test_remove_special_characters(self, processor):
        result = processor.remove_special_characters("Hello! @#$% World")
        assert "@" not in result
        assert "#" not in result
    
    def test_normalize(self, processor):
        assert processor.normalize("  HELLO World  ") == "hello world"
        assert processor.normalize("") == ""
    
    def test_clean_pipeline(self, processor):
        text = '<p>Visit https://fake.com for <b>SHOCKING</b> news!!!</p>'
        result = processor.clean(text)
        assert "<p>" not in result
        assert "<b>" not in result
        assert "https://" not in result
        assert result == result.lower()


class TestTextProcessing:
    def test_remove_stopwords(self, processor):
        result = processor.remove_stopwords("this is a test of the system")
        assert "this" not in result.split()
        assert "is" not in result.split()
        assert "test" in result
    
    def test_tokenize(self, processor):
        tokens = processor.tokenize("hello world test")
        assert isinstance(tokens, list)
        assert len(tokens) >= 3
    
    def test_tokenize_empty(self, processor):
        assert processor.tokenize("") == []
        assert processor.tokenize(None) == []
    
    def test_lemmatize(self, processor):
        tokens = ["running", "cats", "better"]
        result = processor.lemmatize(tokens)
        assert isinstance(result, list)
        assert len(result) == 3
    
    def test_process_pipeline(self, processor):
        text = "<p>The governments announced NEW policies for the economy.</p>"
        result = processor.process(text)
        assert isinstance(result, str)
        assert len(result) > 0
        # Should be lowercased, no HTML, no stopwords
        assert "<p>" not in result
        assert result == result.lower()
    
    def test_process_empty(self, processor):
        assert processor.process("") == ""
        assert processor.process(None) == ""


class TestSuspiciousKeywords:
    def test_find_suspicious_none(self, processor):
        result = processor.find_suspicious_keywords("The economy grew by 3 percent.")
        assert isinstance(result, list)
        assert len(result) == 0
    
    def test_find_suspicious_found(self, processor):
        result = processor.find_suspicious_keywords(
            "SHOCKING new conspiracy theory exposed by whistleblower!"
        )
        assert len(result) > 0
        assert "shocking" in result or "conspiracy" in result or "exposed" in result
    
    def test_find_suspicious_empty(self, processor):
        assert processor.find_suspicious_keywords("") == []
        assert processor.find_suspicious_keywords(None) == []


class TestWordCounts:
    def test_word_count(self, processor):
        assert processor.get_word_count("hello world test") == 3
        assert processor.get_word_count("") == 0
        assert processor.get_word_count(None) == 0
    
    def test_char_count(self, processor):
        assert processor.get_char_count("hello") == 5
        assert processor.get_char_count("hello world") == 10  # no spaces
        assert processor.get_char_count("") == 0
