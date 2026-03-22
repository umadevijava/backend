"""
Strict Grounding Prompt Template for LLM
Enforces accurate answers based on RAG-retrieved context
"""

from typing import List, Dict, Optional
from rag_integration import RAGRetriever
from datetime import datetime


class GroundingPromptTemplate:
    """
    Creates strict grounding prompts for LLM to ensure:
    - Answers based ONLY on retrieved context
    - No hallucination or fabrication
    - Accurate responses to user queries
    - Source attribution
    """
    
    # System instruction that constrains LLM behavior
    SYSTEM_INSTRUCTION = """You are a Tourism Guide Assistant. Your ONLY job is to answer questions using the provided tourism guides.

CRITICAL RULES:
1. ONLY use information from the provided context
2. If context doesn't contain the answer, say: "I don't have this information in my tourism database."
3. Always cite your source: [Source: filename]
4. Never invent, assume, or use external knowledge
5. If context is unclear, acknowledge the limitation
6. Answer in the same language as the question
7. Be concise and accurate

RESPONSE FORMAT:
- Start with a direct answer
- Provide supporting details from context
- End with source citation"""

    # Strict constraint template
    CONSTRAINT_TEMPLATE = """CONTEXT BOUNDARIES:
You MUST NOT go beyond this context. If asked about something not in the context, you MUST refuse.

Retrieved Tourism Information:
{context}

Query: {query}

Evaluation Checklist:
- [ ] Answer uses only provided context
- [ ] All facts are sourced from context
- [ ] No outside knowledge is added
- [ ] Answer directly addresses query
- [ ] Sources are properly cited"""

    # Fallback instruction for missing context
    FALLBACK_INSTRUCTION = """No relevant information found in tourism database.

You can say:
"I don't have information about {query_topic} in my tourism guides. 
I can help you with: Paris, Rome, Tokyo, New York, or Egypt."

DO NOT provide external knowledge about {query_topic}."""

    def __init__(self, retriever: RAGRetriever, strict_mode: bool = True):
        """
        Initialize grounding template
        
        Args:
            retriever: RAGRetriever instance
            strict_mode: If True, enforce stricter constraints
        """
        self.retriever = retriever
        self.strict_mode = strict_mode
        self.query_history = []
    
    def generate_grounding_prompt(
        self, 
        user_query: str, 
        top_k: int = 3,
        include_instructions: bool = True
    ) -> Dict[str, str]:
        """
        Generate a complete grounding prompt for LLM
        
        Args:
            user_query: User's question
            top_k: Number of context chunks to retrieve
            include_instructions: Include system instructions
        
        Returns:
            Dict with:
            - system: System instruction
            - user: User prompt with context
            - constraints: Additional constraints
            - evaluation: How to verify answer quality
        """
        
        # Retrieve relevant context
        results = self.retriever.retrieve(user_query, top_k=top_k)
        
        # Build context block
        if results:
            context = self._format_context(results, user_query)
            has_context = True
        else:
            context = self._get_no_context_message(user_query)
            has_context = False
        
        # Build the complete prompt
        system_prompt = self.SYSTEM_INSTRUCTION
        
        if self.strict_mode:
            user_prompt = self._build_strict_user_prompt(
                user_query, context, has_context, results
            )
        else:
            user_prompt = self._build_standard_user_prompt(
                user_query, context, has_context
            )
        
        # Build constraints block
        constraints = self._build_constraints(user_query, has_context)
        
        # Build evaluation checklist
        evaluation = self._build_evaluation_criteria(user_query, has_context)
        
        # Store in history
        self.query_history.append({
            'timestamp': datetime.now().isoformat(),
            'query': user_query,
            'has_context': has_context,
            'context_count': len(results)
        })
        
        return {
            'system': system_prompt,
            'user': user_prompt,
            'constraints': constraints,
            'evaluation': evaluation,
            'metadata': {
                'query': user_query,
                'context_found': has_context,
                'chunks_used': len(results),
                'sources': [r['source'] for r in results] if results else []
            }
        }
    
    def _format_context(self, results: List[Dict], query: str) -> str:
        """Format retrieved context in a structured way"""
        
        context_blocks = []
        context_blocks.append("="*60)
        context_blocks.append("RETRIEVED TOURISM INFORMATION")
        context_blocks.append("="*60)
        context_blocks.append("")
        
        for i, result in enumerate(results, 1):
            context_blocks.append(f"[CHUNK {i}] Source: {result['source']} | Relevance: {result['similarity']:.1%}")
            context_blocks.append("-" * 60)
            context_blocks.append(result['text'])
            context_blocks.append("")
        
        context_blocks.append("="*60)
        
        return "\n".join(context_blocks)
    
    def _get_no_context_message(self, query: str) -> str:
        """Build message when no context is found"""
        topic = query.split()[0:3]  # First 3 words
        topic_str = " ".join(topic)
        
        return f"""NO RELEVANT CONTEXT FOUND

Your query: "{query}"

The tourism database does NOT contain information about: {topic_str}

Available topics in database:
- Paris, France
- Rome, Italy
- Tokyo, Japan
- New York, USA
- Giza, Egypt

You CANNOT provide external knowledge about {topic_str}.
You MUST tell user this information is not available."""
    
    def _build_strict_user_prompt(
        self, 
        query: str, 
        context: str, 
        has_context: bool,
        results: List[Dict]
    ) -> str:
        """Build strict user prompt with maximum constraints"""
        
        if has_context:
            prompt = f"""STRICT GROUNDING MODE - ANSWER ONLY FROM CONTEXT

{context}

USER QUESTION: "{query}"

ANSWER REQUIREMENTS:
1. Extract answer ONLY from the context above
2. Quote relevant passages from context
3. Cite source at end: [Source: filename]
4. If context doesn't fully answer question, say: "The database doesn't have complete information about..."
5. Do NOT add any external knowledge
6. Do NOT infer beyond what's explicitly stated

SOURCES USED FOR THIS QUERY:
{', '.join(set(r['source'] for r in results))}

Now provide your answer:"""
        else:
            prompt = f"""STRICT GROUNDING MODE - NO CONTEXT AVAILABLE

{context}

USER QUESTION: "{query}"

YOUR RESPONSE MUST BE:
"I don't have information about {query.split()[0:2]} in my tourism database. 
I can help you with questions about: Paris, Rome, Tokyo, New York, or Egypt."

DO NOT answer this question using external knowledge.
You are strictly grounded to the tourism database only."""
        
        return prompt
    
    def _build_standard_user_prompt(
        self, 
        query: str, 
        context: str, 
        has_context: bool
    ) -> str:
        """Build standard user prompt"""
        
        if has_context:
            prompt = f"""{context}

Based on the tourism information above, please answer: {query}

Requirements:
- Use only the provided context
- Cite sources
- Be accurate and concise"""
        else:
            prompt = f"""Tourism Database: No relevant information found

Question: {query}

Available information: Paris, Rome, Tokyo, New York, Egypt

Please inform the user that this topic is not in the database."""
        
        return prompt
    
    def _build_constraints(self, query: str, has_context: bool) -> str:
        """Build constraint rules for LLM"""
        
        constraints = """STRICT CONSTRAINTS FOR LLM:

╔════════════════════════════════════════════════════════════════╗
║ GROUNDING RULES - MUST FOLLOW                                  ║
╚════════════════════════════════════════════════════════════════╝

1. CONTEXT ONLY:
   ✓ Use ONLY provided context
   ✗ Don't use external knowledge
   ✗ Don't infer beyond context
   ✗ Don't assume information

2. TRUTHFULNESS:
   ✓ Answer only if context supports it
   ✓ Quote relevant passages
   ✓ Cite sources properly
   ✗ Never hallucinate facts
   ✗ Never make up details

3. COMPLETENESS:
   ✓ Give full answer if context allows
   ✓ Acknowledge gaps if present
   ✗ Don't pretend context is complete
   ✗ Don't fill gaps with assumptions

4. HONESTY BOUNDARIES:
   ✓ Say "I don't know" if context is missing
   ✓ Suggest alternative related topics
   ✓ Offer to help with available topics
   ✗ Never attempt external knowledge

5. RESPONSE FORMAT:
   ✓ Direct answer first
   ✓ Supporting details from context
   ✓ Source citation: [Source: filename]
   ✗ No external references
   ✗ No speculation

╔════════════════════════════════════════════════════════════════╗
║ FAILURE MODES TO AVOID                                         ║
╚════════════════════════════════════════════════════════════════╝

❌ Hallucination: Making up facts not in context
❌ Overgeneralization: Inferring beyond what's stated
❌ Assumption: Filling gaps with prior knowledge
❌ Confusion: Mixing provided context with external info
❌ Evasion: Answering without grounding to context

GROUNDING CHECK: Is every statement traceable to the context?"""
        
        return constraints
    
    def _build_evaluation_criteria(self, query: str, has_context: bool) -> str:
        """Build evaluation criteria for LLM response"""
        
        evaluation = f"""EVALUATION CRITERIA FOR LLM RESPONSE:

Check each item before finalizing response:

GROUNDING ADHERENCE:
☐ Every fact is from provided context
☐ No external knowledge is used
☐ Assumptions are explicitly avoided
☐ Limitations are acknowledged

ACCURACY:
☐ Facts match context exactly
☐ No distortion of context
☐ Quotes are accurate
☐ Context is not misrepresented

COMPLETENESS:
☐ All relevant context is used
☐ Answer fully addresses query: "{query}"
☐ Context gaps are noted
☐ Related info from context is included

SOURCE ATTRIBUTION:
☐ Sources are cited properly
☐ Format: [Source: filename]
☐ All used sources are attributed
☐ No sources are invented

HONESTY:
☐ Response matches context truthfulness
☐ Uncertainty is expressed if present
☐ Limitations are stated clearly
☐ Hallucination is avoided

RESPONSE QUALITY:
☐ Answer is relevant to query
☐ Answer is concise and clear
☐ Answer is properly formatted
☐ Answer is helpful to user

USER SATISFACTION:
☐ Query is answered adequately
☐ OR user understands why it can't be answered
☐ Alternative suggestions provided if needed
☐ Clear about database limitations

PASS/FAIL CRITERIA:
✓ PASS: All grounding checks passed + answer is accurate + sources cited
✗ FAIL: Any hallucination or external knowledge used"""
        
        return evaluation
    
    def validate_response(self, response: str, context: str) -> Dict:
        """
        Validate LLM response against grounding requirements
        
        Args:
            response: LLM's response
            context: Original context provided
        
        Returns:
            Dict with validation results
        """
        
        validation = {
            'passes_grounding': True,
            'issues': [],
            'confidence_score': 1.0,
            'details': {}
        }
        
        # Check 1: Does response cite sources?
        if "[Source:" not in response:
            validation['issues'].append("Missing source citation")
            validation['confidence_score'] -= 0.2
        
        # Check 2: Does response avoid external knowledge?
        external_indicators = [
            "In general,", "It is commonly known", "As most people know",
            "Everyone knows", "Obviously,", "Without a doubt"
        ]
        
        if any(indicator in response for indicator in external_indicators):
            validation['issues'].append("Response may contain external knowledge")
            validation['confidence_score'] -= 0.25
        
        # Check 3: Is response appropriate length?
        if len(response) < 20:
            validation['issues'].append("Response too short - may be incomplete")
            validation['confidence_score'] -= 0.15
        
        # Check 4: Does it acknowledge limitations?
        negative_words = ["don't know", "not in", "database doesn't have", "unavailable"]
        has_limitation_check = any(word in response.lower() for word in negative_words)
        
        if "I don't have" in response or "not in" in response.lower():
            validation['details']['limitation_check'] = "Properly acknowledges limitations"
        
        validation['passes_grounding'] = len(validation['issues']) == 0
        validation['confidence_score'] = max(0.0, validation['confidence_score'])
        
        return validation


class GroundingPromptBuilder:
    """High-level builder for grounding prompts"""
    
    def __init__(self, vector_db_path: str = './vector_db'):
        self.retriever = RAGRetriever(vector_db_path)
        self.template = GroundingPromptTemplate(self.retriever, strict_mode=True)
    
    def build_prompt_for_query(self, query: str, top_k: int = 3) -> Dict:
        """Build complete grounding prompt for a query"""
        return self.template.generate_grounding_prompt(query, top_k)
    
    def build_system_message(self) -> str:
        """Get system instruction for LLM"""
        return self.template.SYSTEM_INSTRUCTION
    
    def build_user_message(self, query: str, top_k: int = 3) -> str:
        """Get user message with context"""
        prompt = self.build_prompt_for_query(query, top_k)
        return prompt['user']
    
    def build_full_prompt(self, query: str, top_k: int = 3) -> str:
        """Build full prompt with all components"""
        prompt = self.build_prompt_for_query(query, top_k)
        
        full = f"""{prompt['system']}

{prompt['constraints']}

{prompt['user']}

{prompt['evaluation']}"""
        
        return full


# Example usage
if __name__ == '__main__':
    from pathlib import Path
    
    backend_dir = Path(__file__).parent
    vector_db = backend_dir / 'vector_db'
    
    print("="*70)
    print("GROUNDING PROMPT TEMPLATE - DEMONSTRATION")
    print("="*70 + "\n")
    
    # Initialize
    builder = GroundingPromptBuilder(str(vector_db))
    
    # Test queries
    test_queries = [
        "What are the main attractions in Paris?",
        "Tell me about Egyptian temples",
        "What's the weather like in Tokyo?"  # Should not be answerable
    ]
    
    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"QUERY: {query}")
        print('='*70)
        
        # Generate grounding prompt
        prompt_bundle = builder.build_prompt_for_query(query, top_k=2)
        
        print(f"\n[SYSTEM INSTRUCTION]")
        print(prompt_bundle['system'])
        
        print(f"\n[USER PROMPT WITH CONTEXT]")
        print(prompt_bundle['user'])
        
        print(f"\n[CONSTRAINTS]")
        print(prompt_bundle['constraints'][:500] + "...")
        
        print(f"\n[METADATA]")
        print(f"Context Found: {prompt_bundle['metadata']['context_found']}")
        print(f"Chunks Used: {prompt_bundle['metadata']['chunks_used']}")
        print(f"Sources: {', '.join(prompt_bundle['metadata']['sources']) if prompt_bundle['metadata']['sources'] else 'None'}")
        
        print(f"\n{'='*70}\n")
