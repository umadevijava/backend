"""
Pure Python RAG System - No external dependencies except pypdf
Uses simple TF-IDF calculation and cosine similarity
"""

import json
import re
import math
from pathlib import Path
from typing import List, Dict, Set, Tuple
import pypdf


class SimpleTokenizer:
    """Basic tokenizer"""
    @staticmethod
    def tokenize(text: str) -> List[str]:
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        tokens = text.split()
        stop_words = {'the', 'a', 'an', 'and', 'or', 'in', 'at', 'to', 'for', 'of', 'on', 'is', 'was', 'are', 'with', 'as', 'by', 'from', 'it', 'this', 'that', 'be', 'have', 'has', 'do', 'does'}
        return [t for t in tokens if t not in stop_words and len(t) > 2]


class SimpleVectorizer:
    """Lightweight vectorizer"""
    
    def __init__(self):
        self.vocab = {}
        self.idf_weights = {}
        self.doc_count = 0
        
    def fit(self, documents: List[List[str]]):
        """Fit vectorizer on documents"""
        self.doc_count = len(documents)
        term_doc_count = {}
        
        # Count document frequency
        for doc in documents:
            unique_terms = set(doc)
            for term in unique_terms:
                term_doc_count[term] = term_doc_count.get(term, 0) + 1
        
        # Build vocabulary and IDF
        for term, doc_freq in sorted(term_doc_count.items()):
            self.vocab[term] = len(self.vocab)
            self.idf_weights[term] = math.log(self.doc_count / (1 + doc_freq))
    
    def transform(self, documents: List[List[str]]) -> List[Dict[int, float]]:
        """Transform documents to TF-IDF vectors"""
        vectors = []
        
        for doc in documents:
            tf = {}
            for term in doc:
                tf[term] = tf.get(term, 0) + 1
            
            doc_len = len(doc)
            tfidf = {}
            for term, freq in tf.items():
                if term in self.vocab:
                    term_id = self.vocab[term]
                    tfidf[term_id] = (freq / doc_len) * self.idf_weights.get(term, 0)
            
            vectors.append(tfidf)
        
        return vectors


def cosine_similarity(vec1: Dict[int, float], vec2: Dict[int, float]) -> float:
    """Calculate cosine similarity between two sparse vectors"""
    dot_product = 0
    norm1 = 0
    norm2 = 0
    
    all_keys = set(vec1.keys()) | set(vec2.keys())
    
    for key in all_keys:
        v1 = vec1.get(key, 0)
        v2 = vec2.get(key, 0)
        dot_product += v1 * v2
        norm1 += v1 * v1
        norm2 += v2 * v2
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (math.sqrt(norm1) * math.sqrt(norm2))


class RAGSystem:
    """Simple RAG System"""
    
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.documents = []
        self.chunks = []
        self.vectorizer = SimpleVectorizer()
        self.chunk_vectors = []
        self.metadata = []
        
    def load_documents(self) -> List[Dict]:
        """Load all documents with size limits"""
        print(f"[1/5] Loading documents from {self.data_dir}...")
        documents = []
        
        # Load text files
        for txt_file in sorted(self.data_dir.glob('*.txt')):
            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Limit content size
                    if len(content) > 100000:
                        content = content[:100000]  # Limit to 100k chars
                    content = ' '.join(content.split())  # Clean whitespace
                    documents.append({
                        'content': content,
                        'source': txt_file.name,
                        'type': 'text'
                    })
                    print(f"  ✓ {txt_file.name} ({len(content)} chars)")
            except Exception as e:
                print(f"  ✗ {txt_file.name}: {e}")
        
        # Load PDF files with size control
        for pdf_file in sorted(self.data_dir.glob('*.pdf')):
            try:
                pdf_reader = pypdf.PdfReader(pdf_file)
                pdf_text = ""
                
                # Limit to first 10 pages to avoid memory issues
                max_pages = min(10, len(pdf_reader.pages))
                for page_num in range(max_pages):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text:
                        pdf_text += f" [Page {page_num + 1}] {text} "
                    
                    # Stop if content is too large
                    if len(pdf_text) > 100000:
                        pdf_text = pdf_text[:100000]
                        break
                
                if pdf_text:
                    pdf_text = ' '.join(pdf_text.split())  # Clean
                    documents.append({
                        'content': pdf_text,
                        'source': pdf_file.name,
                        'type': 'pdf'
                    })
                    print(f"  ✓ {pdf_file.name} ({max_pages} pages, {len(pdf_text)} chars)")
            except Exception as e:
                print(f"  ✗ {pdf_file.name}: {e}")
        
        print(f"  Total: {len(documents)} documents\n")
        return documents
    
    def chunk_documents(self, documents: List[Dict]) -> List[Dict]:
        """Create chunks with memory efficiency"""
        print(f"[2/5] Chunking documents...")
        chunks = []
        chunk_id = 0
        chunk_size = 300  # Reduced chunk size
        overlap = 30
        
        for doc in documents:
            # Process in smaller batches to save memory
            words = doc['content'].split()
            doc_chunks = 0
            
            # For large documents, process in sections
            section_size = 10000  # Process 10k words at a time
            for section_start in range(0, len(words), section_size):
                section_end = min(section_start + section_size, len(words))
                section_words = words[section_start:section_end]
                
                start = 0
                while start < len(section_words):
                    end = min(start + chunk_size, len(section_words))
                    chunk_words = section_words[start:end]
                    chunk_text = ' '.join(chunk_words)
                    
                    if len(chunk_words) > 5:  # Lowered minimum
                        chunks.append({
                            'id': f"chunk_{chunk_id}",
                            'content': chunk_text,
                            'source': doc['source'],
                            'type': doc['type']
                        })
                        chunk_id += 1
                        doc_chunks += 1
                    
                    start = end - overlap
                    if start >= len(section_words):
                        break
            
            print(f"  {doc['source']}: {doc_chunks} chunks")
        
        print(f"  Total: {len(chunks)} chunks\n")
        return chunks
    
    def vectorize(self, chunks: List[Dict]):
        """Vectorize chunks"""
        print(f"[3/5] Vectorizing chunks...")
        
        tokenized = []
        for chunk in chunks:
            tokens = SimpleTokenizer.tokenize(chunk['content'])
            tokenized.append(tokens)
        
        self.vectorizer.fit(tokenized)
        self.chunk_vectors = self.vectorizer.transform(tokenized)
        self.metadata = chunks
        
        vocab_size = len(self.vectorizer.vocab)
        print(f"  Vocabulary size: {vocab_size} terms")
        print(f"  Vectors created: {len(self.chunk_vectors)}\n")
    
    def build(self):
        """Build system"""
        print("="*70)
        print("TOURISM GUIDE CHATBOT - RAG SYSTEM")
        print("="*70 + "\n")
        
        documents = self.load_documents()
        chunks = self.chunk_documents(documents)
        self.vectorize(chunks)
        
        print("[4/5] Saving metadata...")
        self._save_metadata()
        
        print("[5/5] System ready\n")
        print("="*70)
        print("✓ RAG SYSTEM BUILD COMPLETE")
        print("="*70)
        print(f"  Chunks: {len(self.metadata)}")
        print(f"  Vocabulary: {len(self.vectorizer.vocab)} terms\n")
    
    def _save_metadata(self):
        """Save system state"""
        vector_db_path = Path('./vector_db')
        vector_db_path.mkdir(exist_ok=True)
        
        metadata_file = vector_db_path / 'metadata.json'
        with open(metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
        
        print(f"  ✓ Metadata saved to {metadata_file}")
    
    def query(self, query_text: str, top_k: int = 3) -> List[Dict]:
        """Query system"""
        query_tokens = SimpleTokenizer.tokenize(query_text)
        query_vector = self.vectorizer.transform([query_tokens])[0]
        
        similarities = []
        for i, chunk_vector in enumerate(self.chunk_vectors):
            sim = cosine_similarity(query_vector, chunk_vector)
            similarities.append((i, sim))
        
        # Sort by similarity
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for idx, sim in similarities[:top_k]:
            if sim > 0:
                results.append({
                    'similarity': sim,
                    'metadata': self.metadata[idx]
                })
        
        return results


def main():
    backend_dir = Path(__file__).parent
    rag = RAGSystem(str(backend_dir / 'data'))
    
    try:
        # Build
        rag.build()
        
        # Test
        print("TESTING RAG SYSTEM")
        print("-"*70)
        
        test_queries = [
            "Paris attractions and landmarks",
            "Egyptian temples",
            "Rome ancient sites",
            "Tokyo culture and traditions",
            "New York city"
        ]
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            results = rag.query(query, top_k=2)
            
            if results:
                for i, result in enumerate(results, 1):
                    sim = result['similarity']
                    source = result['metadata']['source']
                    content = result['metadata']['content'][:80]
                    print(f"  {i}. [{sim:.4f}] {source}")
                    print(f"     {content}...")
            else:
                print("  No results found")
        
        print("\n" + "="*70)
        print("✓ Tests completed successfully")
        print("="*70)
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == '__main__':
    import sys
    success = main()
    sys.exit(0 if success else 1)
