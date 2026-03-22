#!/usr/bin/env python
"""Debug document processing"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.document_processor import DocumentProcessor

processor = DocumentProcessor(chunk_size=512, overlap=100)

# Load a single document
with open('data/paris.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Original text length: {len(text)} chars")
print(f"First line: {repr(text.split(chr(10))[0])}")

# Step 1: Clean
cleaned = processor.cleaner.clean_text(text)
print(f"\nAfter cleaning: {len(cleaned)} chars")
print(f"First line after cleaning: {repr(cleaned.split(chr(10))[0])}")

# Check if headers are still there
if '## Overview' in cleaned:
    print("✓ Headers preserved after cleaning")
else:
    print("✗ Headers LOST after cleaning!")
    print("Looking for patterns...")
    print(cleaned[:200])

# Step 2: Section chunks
section_chunks = processor.chunker.chunk_by_section(cleaned)
print(f"\nSection chunks: {len(section_chunks)}")
for i, sc in enumerate(section_chunks):
    print(f"  {i}: {sc['section']} ({len(sc['content'])} chars)")

# Step 3: Full process
chunks = processor.process_document(text, "paris_test")
print(f"\nFinal chunks from process_document: {len(chunks)}")
for i, chunk in enumerate(chunks[:3]):
    print(f"\n  Chunk {i}:")
    print(f"    Document: {chunk['document']}")
    print(f"    Section: {chunk['section']}")
    print(f"    Length: {chunk['length']}")
    print(f"    Content: {chunk['content'][:80]}...")
