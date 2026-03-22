"""
Minimal Memory-Efficient RAG System
"""

import json
import re
import math
from pathlib import Path
from typing import List, Dict
import pypdf


def tokenize(text: str) -> List[str]:
    """Simple tokenizer"""
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    tokens = text.split()
    stop = {'the', 'a', 'an', 'and', 'or', 'in', 'at', 'to', 'for', 'of', 'on', 'is', 'was', 'are'}
    return [t for t in tokens if t not in stop and len(t) > 2]


def load_documents(data_dir: str) -> List[Dict]:
    """Load documents with memory efficiency"""
    print("[1/3] Loading documents...")
    documents = []
    data_path = Path(data_dir)
    
    for txt_file in sorted(data_path.glob('*.txt')):
        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = ' '.join(f.read().split())[:50000]  # Limite content
                if content:
                    documents.append({
                        'id': txt_file.stem,
                        'content': content,
                        'source': txt_file.name
                    })
                    print(f"  ✓ {txt_file.name}")
        except Exception as e:
            print(f"  ✗ {txt_file.name}: {e}")
    
    print(f"✓ {len(documents)} documents loaded\n")
    return documents


def create_chunks(documents: List[Dict], max_chunks: int = 50) -> List[Dict]:
    """Create text chunks"""
    print("[2/3] Creating chunks...")
    chunks = []
    chunk_id = 0
    
    for doc in documents:
        text = doc['content']
        sentences = text.split('. ')
        
        # Group sentences into chunks
        current_chunk = []
        for sentence in sentences:
            current_chunk.append(sentence)
            if len(current_chunk) >= 3 or chunk_id >= max_chunks:  # 3 sentences per chunk
                chunk_text = '. '.join(current_chunk)
                if len(chunk_text) > 50:
                    chunks.append({
                        'id': f"chunk_{chunk_id}",
                        'text': chunk_text,
                        'source': doc['source'],
                        'tokens': tokenize(chunk_text)
                    })
                    chunk_id += 1
                    current_chunk = []
                    
                    if chunk_id >= max_chunks:
                        break
        
        if current_chunk:
            chunk_text = '. '.join(current_chunk)
            if len(chunk_text) > 50:
                chunks.append({
                    'id': f"chunk_{chunk_id}",
                    'text': chunk_text,
                    'source': doc['source'],
                    'tokens': tokenize(chunk_text)
                })
                chunk_id += 1
    
    print(f"✓ {len(chunks)} chunks created\n")
    return chunks


def build_vocabulary(chunks: List[Dict]) -> Dict[str, int]:
    """Build vocabulary"""
    print("[3/3] Building vocabulary...")
    vocab = {}
    
    for chunk in chunks:
        for token in chunk['tokens']:
            if token not in vocab:
                vocab[token] = len(vocab)
    
    print(f"✓ Vocabulary size: {len(vocab)}\n")
    return vocab


def vectorize_chunk(tokens: List[str], vocab: Dict[str, int]) -> Dict[int, int]:
    """Convert tokens to vector"""
    vector = {}
    for token in tokens:
        if token in vocab:
            token_id = vocab[token]
            vector[token_id] = vector.get(token_id, 0) + 1
    return vector


def cosine_similarity(vec1: Dict[int, int], vec2: Dict[int, int]) -> float:
    """Calculate cosine similarity"""
    dot = sum(vec1.get(k, 0) * vec2.get(k, 0) for k in set(vec1) | set(vec2))
    norm1 = math.sqrt(sum(v*v for v in vec1.values()))
    norm2 = math.sqrt(sum(v*v for v in vec2.values()))
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def main():
    backend_dir = Path(__file__).parent
    data_dir = backend_dir / 'data'
    
    print("="*60)
    print("TOURISM GUIDE CHATBOT - RAG SYSTEM")
    print("="*60 + "\n")
    
    # Build
    documents = load_documents(str(data_dir))
    chunks = create_chunks(documents)
    vocab = build_vocabulary(chunks)
    
    # Save metadata
    vector_db_path = backend_dir / 'vector_db'
    vector_db_path.mkdir(exist_ok=True)
    
    metadata = [
        {
            'id': chunk['id'],
            'text': chunk['text'],
            'source': chunk['source']
        }
        for chunk in chunks
    ]
    
    with open(vector_db_path / 'metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    with open(vector_db_path / 'vocab.json', 'w') as f:
        json.dump(vocab, f, indent=2)
    
    print("="*60)
    print("✓ RAG SYSTEM BUILD COMPLETE")
    print("="*60)
    print(f"  Chunks: {len(chunks)}")
    print(f"  Vocabulary: {len(vocab)}")
    print(f"  Storage: {vector_db_path}\n")
    
    # Test
    print("TESTING RAG SYSTEM")
    print("-"*60)
    
    # Vectorize chunks
    chunk_vectors = [vectorize_chunk(chunk['tokens'], vocab) for chunk in chunks]
    
    test_queries = [
        "Paris attractions",
        "Egypt temples",
        "Rome landmarks"
    ]
    
    for query in test_queries:
        query_tokens = tokenize(query)
        query_vector = vectorize_chunk(query_tokens, vocab)
        
        print(f"\nQuery: '{query}'")
        
        # Find similar
        similarities = []
        for i, chunk_vec in enumerate(chunk_vectors):
            sim = cosine_similarity(query_vector, chunk_vec)
            similarities.append((i, sim))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        
        for idx, sim in similarities[:2]:
            if sim > 0:
                text = chunks[idx]['text'][:80]
                source = chunks[idx]['source']
                print(f"  [{sim:.4f}] {source}: {text}...")
    
    print("\n" + "="*60)
    print("✓ Test complete")
    print("="*60)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
