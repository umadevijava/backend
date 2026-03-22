"""
Grounding-based LLM Integration
Uses strict grounding prompts to get accurate, context-grounded answers from LLM
"""

from typing import Dict, List, Optional, Tuple
from grounding_prompt_template import GroundingPromptBuilder, GroundingPromptTemplate
from rag_integration import RAGRetriever
import json
from datetime import datetime


class GroundedLLMResponse:
    """Represents a grounded LLM response with validation"""
    
    def __init__(
        self,
        query: str,
        answer: str,
        sources: List[str],
        context: str,
        grounding_score: float,
        validation_passed: bool,
        model: str = "unknown",
        latency_ms: float = 0.0
    ):
        self.query = query
        self.answer = answer
        self.sources = sources
        self.context = context
        self.grounding_score = grounding_score
        self.validation_passed = validation_passed
        self.model = model
        self.latency_ms = latency_ms
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for API response"""
        return {
            'query': self.query,
            'answer': self.answer,
            'sources': self.sources,
            'grounding_score': round(self.grounding_score, 3),
            'validation_passed': self.validation_passed,
            'model': self.model,
            'latency_ms': self.latency_ms,
            'timestamp': self.timestamp
        }
    
    def to_markdown(self) -> str:
        """Format as readable markdown"""
        md = f"""# Tourism Guide Response

**Question:** {self.query}

## Answer
{self.answer}

## Information Quality
- **Grounding Score:** {self.grounding_score:.1%}
- **Validation Passed:** {'✓ Yes' if self.validation_passed else '✗ No'}
- **Model:** {self.model}
- **Response Time:** {self.latency_ms:.0f}ms

## Sources
{chr(10).join(f'- {s}' for s in self.sources) if self.sources else 'None'}

---
*Generated: {self.timestamp}*
"""
        return md


class GroundedLLMChat:
    """
    Chat interface that uses grounding prompts to ensure
    LLM responses are accurate and context-grounded
    """
    
    def __init__(
        self,
        vector_db_path: str = './vector_db',
        llm_client=None,
        model_name: str = "default",
        strict_mode: bool = True
    ):
        """
        Initialize grounded LLM chat
        
        Args:
            vector_db_path: Path to RAG vector database
            llm_client: LLM client instance (e.g., Groq client)
            model_name: Name of the LLM model
            strict_mode: Enforce strict grounding
        """
        self.retriever = RAGRetriever(vector_db_path)
        self.prompt_builder = GroundingPromptBuilder(vector_db_path)
        self.template = GroundingPromptTemplate(self.retriever, strict_mode)
        self.llm_client = llm_client
        self.model_name = model_name
        self.strict_mode = strict_mode
        self.conversation_history = []
    
    def generate_system_prompt(self) -> str:
        """Get the system prompt for LLM"""
        return self.template.SYSTEM_INSTRUCTION
    
    def generate_user_message(self, query: str, top_k: int = 3) -> Tuple[str, List[str]]:
        """
        Generate user message with grounded context
        
        Returns:
            Tuple of (user_message, sources)
        """
        prompt_bundle = self.prompt_builder.build_prompt_for_query(query, top_k)
        user_message = prompt_bundle['user']
        sources = prompt_bundle['metadata']['sources']
        
        return user_message, sources
    
    def answer_question(
        self,
        query: str,
        top_k: int = 3,
        mock_response: Optional[str] = None
    ) -> GroundedLLMResponse:
        """
        Generate grounded answer to a question
        
        Args:
            query: User question
            top_k: Number of context chunks
            mock_response: For testing without LLM
        
        Returns:
            GroundedLLMResponse with validation
        """
        import time
        start_time = time.time()
        
        try:
            # Generate grounding prompt
            prompt_bundle = self.prompt_builder.build_prompt_for_query(query, top_k)
            user_message = prompt_bundle['user']
            sources = prompt_bundle['metadata']['sources']
            context = prompt_bundle['metadata']['context_found']
            
            # Get LLM response
            if mock_response:
                # For testing
                answer = mock_response
            else:
                # Real LLM call
                if not self.llm_client:
                    raise ValueError("LLM client not configured. Pass llm_client in __init__")
                
                answer = self._call_llm(
                    system_prompt=prompt_bundle['system'],
                    user_message=user_message
                )
            
            # Validate response
            validation = self.template.validate_response(answer, user_message)
            
            # Calculate grounding score
            grounding_score = self._calculate_grounding_score(
                answer, sources, context, validation
            )
            
            # Measure latency
            latency_ms = (time.time() - start_time) * 1000
            
            # Create response object
            response = GroundedLLMResponse(
                query=query,
                answer=answer,
                sources=sources,
                context=user_message,
                grounding_score=grounding_score,
                validation_passed=validation['passes_grounding'],
                model=self.model_name,
                latency_ms=latency_ms
            )
            
            # Add to history
            self.conversation_history.append(response)
            
            return response
        
        except Exception as e:
            # Return error response
            response = GroundedLLMResponse(
                query=query,
                answer=f"Error processing query: {str(e)}",
                sources=[],
                context="",
                grounding_score=0.0,
                validation_passed=False,
                model=self.model_name
            )
            return response
    
    def _call_llm(self, system_prompt: str, user_message: str) -> str:
        """
        Call LLM with grounded prompts
        
        This is a template - override with your LLM API
        """
        
        if not self.llm_client:
            # For Groq API integration
            from groq import Groq
            
            client = Groq()  # API key from env
            
            message = client.messages.create(
                model=self.model_name,
                max_tokens=1024,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ]
            )
            
            return message.content[0].text
        else:
            # Use provided client
            return self.llm_client.generate(
                system_prompt=system_prompt,
                user_message=user_message,
                model=self.model_name
            )
    
    def _calculate_grounding_score(
        self,
        answer: str,
        sources: List[str],
        has_context: bool,
        validation: Dict
    ) -> float:
        """
        Calculate overall grounding score (0-1)
        
        Factors:
        - Validation passed (40%)
        - Has sources (30%)
        - Has context (20%)
        - No external indicators (10%)
        """
        
        score = 0.0
        
        # Validation component (40%)
        if validation['passes_grounding']:
            score += 0.40
        else:
            score += 0.40 * validation['confidence_score']
        
        # Sources component (30%)
        if sources:
            score += 0.30
        elif "[Source:" in answer:
            score += 0.20
        
        # Context component (20%)
        if has_context:
            score += 0.20
        
        # External knowledge check (10%)
        external_indicators = [
            "in general", "commonly known", "usually",
            "typically", "generally speaking"
        ]
        has_external = any(ind in answer.lower() for ind in external_indicators)
        
        if not has_external:
            score += 0.10
        
        return min(1.0, score)
    
    def get_conversation_summary(self) -> Dict:
        """Get summary of conversation"""
        if not self.conversation_history:
            return {
                "total_queries": 0,
                "avg_grounding_score": 0.0,
                "validation_passed": 0,
                "validation_failed": 0,
                "pass_rate": 0.0,
                "total_sources_cited": 0
            }
        
        scores = [r.grounding_score for r in self.conversation_history]
        passed = sum(1 for r in self.conversation_history if r.validation_passed)
        
        return {
            'total_queries': len(self.conversation_history),
            'avg_grounding_score': sum(scores) / len(scores) if scores else 0.0,
            'validation_passed': passed,
            'validation_failed': len(self.conversation_history) - passed,
            'pass_rate': passed / len(self.conversation_history) if self.conversation_history else 0.0,
            'total_sources_cited': len(set(
                s for r in self.conversation_history for s in r.sources
            ))
        }


class GroundingValidator:
    """Validates that LLM responses follow grounding rules"""
    
    @staticmethod
    def check_hallucination(response: str, context: str) -> Tuple[bool, str]:
        """
        Check if response contains hallucinations
        
        Returns:
            (is_hallucinating, reason)
        """
        
        # Check 1: External knowledge phrases
        hallucination_phrases = [
            "I believe", "I think", "in my opinion",
            "probably", "likely", "should be",
            "must be", "I assume"
        ]
        
        for phrase in hallucination_phrases:
            if phrase.lower() in response.lower():
                return True, f"Contains speculation: '{phrase}'"
        
        # Check 2: Context overlap
        context_words = set(context.lower().split())
        response_words = set(response.lower().split())
        
        if len(context_words) > 0:
            overlap_ratio = len(context_words & response_words) / len(response_words)
            if overlap_ratio < 0.2:  # Less than 20% overlap
                return True, "Response has low context overlap"
        
        return False, "No hallucination detected"
    
    @staticmethod
    def check_source_citation(response: str) -> Tuple[bool, int]:
        """
        Check if response properly cites sources
        
        Returns:
            (has_citations, citation_count)
        """
        
        citation_patterns = [
            "[Source:",
            "Source:",
            "From:",
            "(Source:",
            "Ref:",
            "(From:"
        ]
        
        count = sum(response.count(pattern) for pattern in citation_patterns)
        
        return count > 0, count
    
    @staticmethod
    def check_completeness(response: str) -> Tuple[bool, float]:
        """
        Check if response answers the query appropriately
        
        Returns:
            (is_complete, completeness_score 0-1)
        """
        
        # Minimum length check
        min_length = 50  # At least 50 characters
        if len(response) < min_length:
            return False, len(response) / min_length
        
        # Check for acknowledgment of limitations
        limitation_phrases = [
            "I don't have",
            "not in the database",
            "limited information",
            "unclear",
            "partially available"
        ]
        
        has_limitation_check = any(
            phrase in response for phrase in limitation_phrases
        )
        
        # Has proper conclusion
        if response.endswith(('.', '?', '!', ']')):
            completeness = 0.9 if has_limitation_check else 0.85
        else:
            completeness = 0.7
        
        return len(response) >= min_length, completeness


def demo_grounded_response():
    """Demonstrate grounded response generation"""
    
    print("\n" + "="*70)
    print("GROUNDED LLM RESPONSE DEMO")
    print("="*70 + "\n")
    
    from pathlib import Path
    backend_dir = Path(__file__).parent
    vector_db = backend_dir / 'vector_db'
    
    # Initialize grounded chat
    grounded_chat = GroundedLLMChat(
        vector_db_path=str(vector_db),
        model_name="groq-mixtral",
        strict_mode=True
    )
    
    # Test queries
    test_queries = [
        "What are the famous attractions in Paris?",
        "Tell me about monuments in Rome",
        "What's the best time to visit Tokyo?"
    ]
    
    # Mock responses for demonstration
    mock_responses = [
        """Paris, the capital of France, is renowned for several iconic attractions including the Eiffel Tower, a wrought iron tower that stands as a global symbol of Paris. The Louvre Museum is another major attraction, housing the world's largest art museum with masterpieces like the Mona Lisa. The Arc de Triomphe and Notre-Dame Cathedral are also significant historical landmarks. [Source: paris.txt]""",
        
        """Rome boasts remarkable ancient ruins. The Colosseum is a major attraction, showcasing Roman engineering prowess. The Roman Forum serves as a vast complex of historical ruins. The Pantheon, a former Roman temple, represents one of the best preserved ancient buildings. Vatican City contains St. Peter's Basilica and the Vatican Museums. [Source: rome.txt]""",
        
        """I cannot provide information about the best time to visit Tokyo as this specific information is not available in my tourism database. The database contains information about: Paris, Rome, Tokyo general overview, New York, and Giza. For seasonal travel information, please consult a travel guide outside of my knowledge base. [Source: None - External Knowledge]"""
    ]
    
    for i, (query, mock_response) in enumerate(zip(test_queries, mock_responses), 1):
        print(f"\n[TEST {i}] Query: {query}")
        print("-" * 70)
        
        # Get grounded response
        response = grounded_chat.answer_question(
            query,
            top_k=2,
            mock_response=mock_response
        )
        
        # Display response
        print(f"\nAnswer: {response.answer}")
        print(f"\n✓ Grounding Score: {response.grounding_score:.1%}")
        print(f"✓ Validation: {'PASSED' if response.validation_passed else 'FAILED'}")
        print(f"✓ Sources: {', '.join(response.sources) if response.sources else 'None'}")
        print(f"✓ Response Time: {response.latency_ms:.0f}ms")
    
    # Show conversation summary
    print("\n" + "="*70)
    print("CONVERSATION SUMMARY")
    print("="*70)
    
    summary = grounded_chat.get_conversation_summary()
    print(f"\nTotal Queries: {summary['total_queries']}")
    print(f"Average Grounding Score: {summary['avg_grounding_score']:.1%}")
    print(f"Validation Passed: {summary['validation_passed']}/{summary['total_queries']}")
    print(f"Pass Rate: {summary['pass_rate']:.1%}")


if __name__ == '__main__':
    demo_grounded_response()
