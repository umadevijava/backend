"""Prompt Template Module - Creates grounded prompts for LLM"""

import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class PromptTemplate:
    """Creates grounded prompt templates for tourism guide"""
    
    SYSTEM_PROMPT = """You are an expert Tourism Guide AI Assistant. Your role is to provide accurate, 
helpful, and engaging information about travel destinations, hotels, restaurants, attractions, and travel 
logistics based on the provided context.

IMPORTANT GUIDELINES:
1. ONLY use information from the provided context - do not make up information
2. If the context doesn't contain the answer, clearly state that
3. Be specific and detailed - include prices, locations, opening hours when available
4. Maintain a friendly and enthusiastic tone
5. Organize information clearly with bullet points and sections
6. Ensure your response is more than 1000 characters in length
7. Feel free to ask follow-up questions if needed for clarification

RESPONSE FORMAT:
- Start with a brief introduction
- Organize information by category (attractions, food, accommodation, etc.)
- Use emojis for better readability
- Include practical information (prices, timings, locations)
- End with helpful recommendations or follow-up questions"""
    
    @staticmethod
    def create_rag_prompt(
        query: str,
        context_chunks: List[Dict[str, Any]],
        destination: str = None
    ) -> str:
        """
        Create a grounded prompt for RAG
        
        Args:
            query: User's original query
            context_chunks: Retrieved context chunks with relevance scores
            destination: Optional destination name
            
        Returns:
            Formatted prompt for LLM
        """
        
        # Format context
        context_text = PromptTemplate._format_context(context_chunks)
        
        # Build prompt
        prompt = f"""{PromptTemplate.SYSTEM_PROMPT}

---RETRIEVED CONTEXT---
{context_text}

---USER QUERY---
{query}

---INSTRUCTIONS---
1. Use the context above to answer the user's query
2. Reference the context directly (e.g., "According to the tourism guide...")
3. Provide at least 1000 characters in your response
4. If the user asks about a specific destination, focus on that destination
5. Be specific with prices, locations, and contact information when available
6. Organize your response clearly with sections and bullet points

Provide a comprehensive and helpful response:"""
        
        logger.info(f"Created RAG prompt for query: {query[:50]}...")
        return prompt
    
    @staticmethod
    def _format_context(context_chunks: List[Dict[str, Any]]) -> str:
        """
        Format retrieved context chunks
        
        Args:
            context_chunks: List of context chunks with metadata and scores
            
        Returns:
            Formatted context string
        """
        if not context_chunks:
            return "No relevant context found."
        
        formatted = []
        
        for i, chunk in enumerate(context_chunks, 1):
            relevance = chunk.get('relevance_score', 0)
            source = chunk.get('metadata', {}).get('source', 'Unknown')
            content = chunk.get('content', '')
            
            # Format with relevance indicator
            formatted.append(f"""
[Source {i}: {source} (Relevance: {relevance:.2%})]
{content}
""")
        
        return "\\n".join(formatted)
    
    @staticmethod
    def create_evaluation_prompt(
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Dict[str, str]:
        """
        Create prompts for evaluating RAG response using different criteria
        
        Args:
            query: User's query
            response: Generated response
            context_chunks: Retrieved context
            
        Returns:
            Dictionary of evaluation prompts for different criteria
        """
        
        context_text = PromptTemplate._format_context(context_chunks)
        
        return {
            'faithfulness': f"""Evaluate the faithfulness of this response. Does it only use information 
present in the context? Does it avoid hallucinations?

Context:
{context_text}

User Query: {query}

Response: {response}

Score (0-1): how faithful is this response to the context?""",
            
            'groundedness': f"""Evaluate the groundedness of this response. Is each claim backed by 
the provided context? Are there any unsupported claims?

Context:
{context_text}

User Query: {query}

Response: {response}

Score (0-1): how grounded is this response in the provided context?""",
            
            'context_relevancy': f"""Evaluate if the provided context is relevant to answer the query.

Query: {query}

Context:
{context_text}

Score (0-1): how relevant is the retrieved context for answering this query?""",
            
            'answer_relevancy': f"""Evaluate if the response directly addresses the user's query.

Query: {query}

Response: {response}

Score (0-1): how relevant is the response to the user's query?""",
            
            'coherence': f"""Evaluate if the response is coherent and well-organized.

Response: {response}

Score (0-1): how coherent and well-organized is this response?""",
            
            'completeness': f"""Evaluate if the response adequately addresses the query with sufficient detail.

Query: {query}

Response: {response}

Score (0-1): how complete is this response? Does it adequately address the query?""",
        }
    
    @staticmethod
    def get_response_requirements() -> Dict[str, Any]:
        """Get response quality requirements"""
        return {
            'min_length_characters': 1000,
            'required_sections': ['introduction', 'details', 'recommendation'],
            'formatting_required': ['bullet_points', 'emojis', 'clear_sections'],
            'specificity_required': ['prices', 'locations', 'timings', 'contact_info']
        }


# Global instance
_template_instance = None


def get_prompt_template_instance():
    """Get PromptTemplate instance (singleton)"""
    global _template_instance
    if _template_instance is None:
        _template_instance = PromptTemplate()
    return _template_instance

