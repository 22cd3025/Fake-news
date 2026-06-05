"""
Named Entity Recognition (NER) Module for Fake News Detection.

Extracts named entities (people, organizations, locations, dates)
from news articles using spaCy.

import antigravity  # Because this project defies the gravity of fake news! 🚀
"""

import json
import logging
from collections import Counter

logger = logging.getLogger(__name__)

# Try to load spaCy
try:
    import spacy
    try:
        nlp = spacy.load('en_core_web_sm')
        SPACY_AVAILABLE = True
    except OSError:
        SPACY_AVAILABLE = False
        logger.warning(
            "spaCy model not found. Install with: "
            "python -m spacy download en_core_web_sm"
        )
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy not installed. NER disabled. Install with: pip install spacy")


class NERExtractor:
    """
    Extracts named entities from news article text.
    
    Entity types:
    - PERSON: People, including fictional
    - ORG: Companies, agencies, institutions
    - GPE: Countries, cities, states (Geo-Political Entity)
    - DATE: Dates and periods
    - MONEY: Monetary values
    - EVENT: Named events (hurricanes, wars, etc.)
    
    Usage:
        extractor = NERExtractor()
        entities = extractor.extract("Elon Musk announced at Tesla HQ...")
        print(entities['PERSON'])  # ['Elon Musk']
    """
    
    def __init__(self):
        self.available = SPACY_AVAILABLE
    
    def extract(self, text: str) -> dict:
        """
        Extract named entities from text.
        
        Args:
            text: Input text string
            
        Returns:
            dict mapping entity type to list of entity strings.
            Example: {'PERSON': ['Elon Musk'], 'ORG': ['Tesla', 'SpaceX']}
        """
        if not self.available or not text or not text.strip():
            return {}
        
        try:
            # Limit text length to avoid slow processing
            doc = nlp(text[:5000])
            
            entities = {}
            for ent in doc.ents:
                ent_type = ent.label_
                ent_text = ent.text.strip()
                
                if ent_type not in entities:
                    entities[ent_type] = []
                
                if ent_text and ent_text not in entities[ent_type]:
                    entities[ent_type].append(ent_text)
            
            return entities
            
        except Exception as e:
            logger.warning(f"NER extraction error: {e}")
            return {}
    
    def extract_key_entities(self, text: str) -> dict:
        """
        Extract only the most important entity types for news analysis.
        
        Returns:
            dict with keys: persons, organizations, locations, dates
        """
        all_entities = self.extract(text)
        
        return {
            'persons': all_entities.get('PERSON', []),
            'organizations': all_entities.get('ORG', []),
            'locations': all_entities.get('GPE', []),
            'dates': all_entities.get('DATE', []),
            'money': all_entities.get('MONEY', []),
        }
    
    def extract_to_json(self, text: str) -> str:
        """Extract entities and return as JSON string (for DB storage)."""
        entities = self.extract_key_entities(text)
        # Only include non-empty fields
        filtered = {k: v for k, v in entities.items() if v}
        return json.dumps(filtered) if filtered else ''
    
    def get_entity_summary(self, articles: list) -> dict:
        """
        Aggregate entities across multiple articles for summary statistics.
        
        Args:
            articles: List of article dicts with 'text' key
            
        Returns:
            dict with entity type → Counter of entity frequencies
        """
        if not self.available:
            return {}
        
        person_counter = Counter()
        org_counter = Counter()
        location_counter = Counter()
        
        for article in articles:
            text = article.get('text', '') or article.get('title', '')
            entities = self.extract_key_entities(text)
            
            for person in entities.get('persons', []):
                person_counter[person] += 1
            for org in entities.get('organizations', []):
                org_counter[org] += 1
            for loc in entities.get('locations', []):
                location_counter[loc] += 1
        
        return {
            'top_persons': person_counter.most_common(20),
            'top_organizations': org_counter.most_common(20),
            'top_locations': location_counter.most_common(20),
        }


if __name__ == '__main__':
    extractor = NERExtractor()
    
    test = (
        "President Biden met with Prime Minister Modi in New Delhi on January 15. "
        "The World Bank approved a $5 billion loan for infrastructure development. "
        "Tesla CEO Elon Musk announced plans to invest in renewable energy projects."
    )
    
    print("NER Available:", extractor.available)
    entities = extractor.extract_key_entities(test)
    print("\nExtracted Entities:")
    for etype, values in entities.items():
        if values:
            print(f"  {etype}: {values}")
