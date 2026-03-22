"""
RAG Retriever - Integration module for chatbot
Loads pre-built RAG system and performs queries
"""

import json
import re
import math
from pathlib import Path
from typing import List, Dict, Tuple


class RAGRetriever:
    """Retrieves relevant chunks for user queries"""
    
    def __init__(self, vector_db_path: str = './vector_db'):
        self.vector_db_path = Path(vector_db_path)
        self.metadata = []
        self.vocab = {}
        self.chunk_vectors = []
        
        self._load_system()
    
    def _load_system(self):
        """Load RAG system from disk"""
        metadata_file = self.vector_db_path / 'metadata.json'
        vocab_file = self.vector_db_path / 'vocab.json'
        
        if not metadata_file.exists():
            raise FileNotFoundError(f"RAG system not found at {self.vector_db_path}")
        
        with open(metadata_file, 'r') as f:
            self.metadata = json.load(f)
        
        with open(vocab_file, 'r') as f:
            self.vocab = json.load(f)
        
        print(f"[OK] RAG system loaded: {len(self.metadata)} chunks, {len(self.vocab)} vocab")
    
    def tokenize(self, text: str) -> List[str]:
        """Tokenize query text"""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        tokens = text.split()
        stop = {'the', 'a', 'an', 'and', 'or', 'in', 'at', 'to', 'for', 'of', 'on', 'is', 'was', 'are'}
        return [t for t in tokens if t not in stop and len(t) > 2]
    
    def vectorize(self, tokens: List[str]) -> Dict[int, int]:
        """Convert tokens to vector"""
        vector = {}
        for token in tokens:
            if token in self.vocab:
                token_id = int(self.vocab[token])
                vector[token_id] = vector.get(token_id, 0) + 1
        return vector
    
    def cosine_similarity(self, vec1: Dict[int, int], vec2: Dict[int, int]) -> float:
        """Cosine similarity"""
        dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in set(vec1) | set(vec2))
        norm1 = math.sqrt(sum(v*v for v in vec1.values())) if vec1 else 0
        norm2 = math.sqrt(sum(v*v for v in vec2.values())) if vec2 else 0
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return dot / (norm1 * norm2)
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Dict]:
        """Retrieve similar chunks"""
        query_tokens = self.tokenize(query)
        query_vector = self.vectorize(query_tokens)
        
        if not query_vector:  # No matching tokens
            return []
        
        results = []
        for i, chunk in enumerate(self.metadata):
            chunk_tokens = self.tokenize(chunk['text'])
            chunk_vector = self.vectorize(chunk_tokens)
            
            sim = self.cosine_similarity(query_vector, chunk_vector)
            if sim > 0:
                results.append({
                    'similarity': sim,
                    'text': chunk['text'],
                    'source': chunk['source'],
                    'id': chunk['id']
                })
        
        # Sort by similarity
        results.sort(key=lambda x: x['similarity'], reverse=True)
        
        return results[:top_k]
    
    def get_context(self, query: str, top_k: int = 3) -> str:
        """Get formatted context for LLM"""
        chunks = self.retrieve(query, top_k=top_k)
        
        if not chunks:
            return "No relevant information found in the knowledge base."
        
        context = "**Relevant Context:**\n\n"
        for i, chunk in enumerate(chunks, 1):
            context += f"{i}. **Source:** {chunk['source']} (Relevance: {chunk['similarity']:.1%})\n"
            context += f"   {chunk['text']}\n\n"
        
        return context
    
    def get_sources(self, query: str, top_k: int = 3) -> List[str]:
        """Get unique sources for a query"""
        chunks = self.retrieve(query, top_k=top_k)
        sources = list(set(chunk['source'] for chunk in chunks))
        return sources


class ChatbotIntegration:
    """Easy integration with chatbot"""
    
    def __init__(self, vector_db_path: str = './vector_db'):
        self.retriever = RAGRetriever(vector_db_path)
    
    def answer_question(self, question: str, system_prompt: str = "") -> Dict:
        """
        Prepare context for LLM to answer a question
        
        Returns dict with:
        - question: original question
        - context: formatted context from RAG
        - sources: source documents used
        - retrieval_score: average similarity score
        """
        chunks = self.retriever.retrieve(question, top_k=3)
        
        context = "Tourist Guide Knowledge Base:\n\n"
        for chunk in chunks:
            context += f"- {chunk['text']}\n\n"
        
        sources = list(set(chunk['source'] for chunk in chunks))
        avg_score = sum(c['similarity'] for c in chunks) / len(chunks) if chunks else 0
        
        return {
            'question': question,
            'context': context,
            'sources': sources,
            'retrieval_score': avg_score,
            'has_context': len(chunks) > 0
        }


# Example usage
if __name__ == '__main__':
    try:
        backend_dir = Path(__file__).parent
        vector_db = backend_dir / 'vector_db'
        
        # Initialize
        retriever = RAGRetriever(str(vector_db))
        
        # Example queries
        test_queries = [
            "What are the main attractions in Paris?",
            "Tell me about Egyptian temples",
            "Best things to do in Rome",
            "Tokyo tourist sites",
            "New York landmarks"
        ]
        
        print("\n" + "="*60)
        print("RAG RETRIEVER - TEST QUERIES")
        print("="*60 + "\n")
        
        for query in test_queries:
            print(f"Query: {query}")
            results = retriever.retrieve(query, top_k=2)
            
            if results:
                for i, result in enumerate(results, 1):
                    print(f"  {i}. [{result['similarity']:.1%}] {result['source']}")
                    print(f"     {result['text'][:100]}...")
            else:
                print("  No results found")
            print()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
