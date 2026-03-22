"""Query Expansion Module - Expands user queries to improve retrieval"""

import logging
from typing import List
import re

logger = logging.getLogger(__name__)


class QueryExpansion:
    """Expands queries to improve retrieval accuracy"""
    
    @staticmethod
    def expand_query(query: str) -> List[str]:
        """
        Expand a query into multiple search variations
        
        Args:
            query: Original user query
            
        Returns:
            List of expanded queries
        """
        expanded = [query]  # Include original
        
        # Strategy 1: Add synonyms for common tourism terms
        synonyms = QueryExpansion._get_synonyms(query)
        expanded.extend(synonyms)
        
        # Strategy 2: Break into sub-queries for compound questions
        sub_queries = QueryExpansion._break_into_subqueries(query)
        expanded.extend(sub_queries)
        
        # Strategy 3: Add keywords from query
        keywords = QueryExpansion._extract_keywords(query)
        expanded.extend(keywords)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_queries = []
        for q in expanded:
            if q.lower() not in seen:
                seen.add(q.lower())
                unique_queries.append(q)
        
        logger.info(f"Expanded query '{query}' into {len(unique_queries)} variations")
        return unique_queries
    
    @staticmethod
    def _get_synonyms(query: str) -> List[str]:
        """Get synonym-based query variations"""
        synonyms_map = {
            'hotel': ['accommodation', 'lodging', 'stay', 'resort', 'guesthouse', 'inn'],
            'restaurant': ['dining', 'food', 'eat', 'cuisine', 'eatery', 'cafe'],
            'attraction': ['sight', 'place', 'destination', 'landmark', 'monument', 'tour'],
            'beautiful': ['scenic', 'stunning', 'lovely', 'picturesque'],
            'cheap': ['affordable', 'budget', 'inexpensive', 'economical'],
            'expensive': ['luxury', 'premium', 'high-end', 'costly'],
            'best': ['top', 'finest', 'greatest', 'most popular'],
            'visit': ['tour', 'explore', 'see', 'go to', 'check out'],
        }
        
        variations = []
        query_lower = query.lower()
        
        for original, synonyms_list in synonyms_map.items():
            if original in query_lower:
                for synonym in synonyms_list:
                    new_query = query_lower.replace(original, synonym)
                    if new_query != query_lower:
                        variations.append(new_query)
        
        return variations
    
    @staticmethod
    def _break_into_subqueries(query: str) -> List[str]:
        """Break compound queries into sub-queries"""
        sub_queries = []
        
        # Split by 'and' or 'or'
        parts = re.split(r'\s+(?:and|or)\s+', query, flags=re.IGNORECASE)
        
        if len(parts) > 1:
            sub_queries.extend(parts)
        
        # Split by question marks
        parts = query.split('?')
        if len(parts) > 1:
            sub_queries.extend([p.strip() + '?' for p in parts if p.strip()])
        
        return [q for q in sub_queries if q and q != query]
    
    @staticmethod
    def _extract_keywords(query: str) -> List[str]:
        """Extract key concepts from query as separate searches"""
        # Common stop words to exclude
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'is', 'is', 'am', 'are', 'be', 'been', 'being', 'have', 'has',
            'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may',
            'might', 'can', 'must', 'shall', 'should', 'i', 'you', 'he', 'she',
            'it', 'we', 'they', 'what', 'which', 'who', 'when', 'where', 'why'
        }
        
        # Extract words longer than 3 characters (likely keywords)
        words = query.lower().split()
        keywords = [
            word.strip('.,!?;:') for word in words
            if len(word.strip('.,!?;:')) > 3 and word.lower() not in stop_words
        ]
        
        return keywords


def get_query_expansion() -> QueryExpansion:
    """Get query expansion service"""
    return QueryExpansion()

