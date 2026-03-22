"""Evaluation Module - Evaluates RAG responses using RAGAS metrics"""

import logging
from typing import Dict, List, Any, Optional
from groq import Groq

logger = logging.getLogger(__name__)


class RAGEvaluator:
    """Evaluates RAG responses using RAGAS metrics"""
    
    def __init__(self, groq_client: Groq = None, model: str = "gemma-7b-it"):
        """
        Initialize RAG evaluator
        
        Args:
            groq_client: Groq client for evaluation
            model: Model to use for evaluation
        """
        self.groq_client = groq_client
        self.model = model
        logger.info(f"RAGEvaluator initialized with model: {model}")
    
    async def evaluate_response(
        self,
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Evaluate a RAG response across multiple metrics
        
        Args:
            query: User's original query
            response: Generated response
            context_chunks: Retrieved context chunks
            
        Returns:
            Evaluation results dictionary
        """
        
        evaluation_results = {
            'query': query,
            'response_length': len(response),
            'num_context_chunks': len(context_chunks),
            'metrics': {}
        }
        
        # Evaluate each metric
        metrics = [
            ('faithfulness', self._evaluate_faithfulness),
            ('groundedness', self._evaluate_groundedness),
            ('context_relevancy', self._evaluate_context_relevancy),
            ('answer_relevancy', self._evaluate_answer_relevancy),
        ]
        
        for metric_name, metric_func in metrics:
            try:
                score = await metric_func(query, response, context_chunks)
                evaluation_results['metrics'][metric_name] = score
                logger.info(f"{metric_name}: {score:.2f}")
            except Exception as e:
                logger.error(f"Error evaluating {metric_name}: {str(e)}")
                evaluation_results['metrics'][metric_name] = 0.0
        
        # Calculate overall score
        evaluation_results['overall_score'] = self._calculate_overall_score(
            evaluation_results['metrics']
        )
        
        # Check if response meets minimum requirements
        evaluation_results['meets_minimum_length'] = len(response) >= 1000
        
        return evaluation_results
    
    async def _evaluate_faithfulness(
        self,
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate faithfulness: Does response only use context info?
        
        Returns: Score 0-1
        """
        if not self.groq_client:
            return self._simple_evaluate_faithfulness(response, context_chunks)
        
        try:
            prompt = f'''Evaluate if this response is faithful to the provided context.
Only use information from context. Score 0-1 where 1 means completely faithful.

Context: {self._format_context_brief(context_chunks)}

Response: {response}

Respond with ONLY a number between 0 and 1.'''
            
            score = await self._get_llm_score(prompt)
            return score
        
        except Exception as e:
            logger.error(f"Error in faithfulness evaluation: {str(e)}")
            return self._simple_evaluate_faithfulness(response, context_chunks)
    
    async def _evaluate_groundedness(
        self,
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate groundedness: Are claims backed by context?
        
        Returns: Score 0-1
        """
        if not self.groq_client:
            return self._simple_evaluate_groundedness(response, context_chunks)
        
        try:
            prompt = f'''Evaluate if this response is grounded in the provided context.
Each claim should be supported by the context. Score 0-1.

Context: {self._format_context_brief(context_chunks)}

Response: {response}

Respond with ONLY a number between 0 and 1.'''
            
            score = await self._get_llm_score(prompt)
            return score
        
        except Exception as e:
            logger.error(f"Error in groundedness evaluation: {str(e)}")
            return self._simple_evaluate_groundedness(response, context_chunks)
    
    async def _evaluate_context_relevancy(
        self,
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate context relevancy: Is retrieved context relevant to query?
        
        Returns: Score 0-1
        """
        if not context_chunks:
            return 0.0
        
        # Average relevance scores of context chunks
        relevance_scores = [
            chunk.get('relevance_score', 0) for chunk in context_chunks
        ]
        
        return sum(relevance_scores) / len(relevance_scores) if relevance_scores else 0.0
    
    async def _evaluate_answer_relevancy(
        self,
        query: str,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """
        Evaluate answer relevancy: Does response address the query?
        
        Returns: Score 0-1
        """
        if not self.groq_client:
            return self._simple_evaluate_answer_relevancy(query, response)
        
        try:
            prompt = f"""Evaluate if this response adequately addresses the user's query.
Score 0-1 where 1 means perfectly addresses the query.

Query: {query}

Response: {response}

Respond with ONLY a number between 0 and 1."""
            
            score = await self._get_llm_score(prompt)
            return score
        
        except Exception as e:
            logger.error(f"Error in answer relevancy evaluation: {str(e)}")
            return self._simple_evaluate_answer_relevancy(query, response)
    
    async def _get_llm_score(self, prompt: str) -> float:
        """
        Get score from LLM
        
        Args:
            prompt: Evaluation prompt
            
        Returns:
            Score between 0-1
        """
        if not self.groq_client:
            return 0.5  # Default score
        
        try:
            response = self.groq_client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=self.model,
                temperature=0.1,
                max_tokens=10
            )
            
            score_str = response.choices[0].message.content.strip()
            score = float(score_str)
            return min(1.0, max(0.0, score))  # Clamp between 0-1
        
        except Exception as e:
            logger.error(f"Error getting LLM score: {str(e)}")
            return 0.5
    
    def _simple_evaluate_faithfulness(
        self,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """Simple heuristic for faithfulness evaluation"""
        if not context_chunks:
            return 0.3
        
        # Check if response uses context information
        context_text = ' '.join([chunk.get('content', '').lower() for chunk in context_chunks])
        response_lower = response.lower()
        
        # Simple keyword overlap check
        words = set(response_lower.split())
        context_words = set(context_text.split())
        overlap = len(words & context_words) / len(words) if words else 0
        
        return min(1.0, overlap)
    
    def _simple_evaluate_groundedness(
        self,
        response: str,
        context_chunks: List[Dict[str, Any]]
    ) -> float:
        """Simple heuristic for groundedness evaluation"""
        # Higher groundedness if response length is proportional to context
        context_length = sum([len(chunk.get('content', '')) for chunk in context_chunks])
        response_length = len(response)
        
        if context_length == 0:
            return 0.5
        
        ratio = min(1.0, response_length / (context_length / 2))
        return ratio * 0.8  # Scale to 0.8 max
    
    def _simple_evaluate_answer_relevancy(
        self,
        query: str,
        response: str
    ) -> float:
        """Simple heuristic for answer relevancy"""
        # Check keyword overlap between query and response
        query_words = set(query.lower().split())
        response_words = set(response.lower().split())
        
        overlap = len(query_words & response_words) / len(query_words) if query_words else 0
        
        # Also check if response is substantive (not too short)
        if len(response) < 100:
            return overlap * 0.5
        elif len(response) >= 1000:
            return min(1.0, overlap + 0.2)
        
        return overlap
    
    def _format_context_brief(self, context_chunks: List[Dict[str, Any]]) -> str:
        """Format context for brevity"""
        if not context_chunks:
            return "No context"
        
        brief = []
        for chunk in context_chunks[:3]:  # Use top 3
            content = chunk.get('content', '')[:200]  # First 200 chars
            brief.append(content)
        
        return " ".join(brief)
    
    def _calculate_overall_score(self, metrics: Dict[str, float]) -> float:
        """Calculate overall evaluation score"""
        if not metrics:
            return 0.0
        
        # Weight the metrics
        weights = {
            'faithfulness': 0.3,
            'groundedness': 0.25,
            'answer_relevancy': 0.25,
            'context_relevancy': 0.2
        }
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for metric_name, weight in weights.items():
            if metric_name in metrics:
                weighted_score += metrics[metric_name] * weight
                total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0


def get_rag_evaluator(groq_client: Groq = None) -> RAGEvaluator:
    """Get RAG evaluator instance"""
    return RAGEvaluator(groq_client)

