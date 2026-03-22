#!/usr/bin/env python
"""Quick test of chunking logic"""

# Test chunk_by_section directly
text = """# Paris, France - The City of Light

## Overview
Paris is the capital of France. It's famous for the Eiffel Tower.

## History
Founded in the 3rd century BC. It became a major power.

## Attractions
1. Eiffel Tower
2. Louvre Museum
"""

lines = text.split('\n')
chunks = []
current_section = "General"
current_content = []

for line in lines:
    line_stripped = line.strip()
    is_header = (line_stripped.startswith('#') or 
                (line_stripped and line_stripped.isupper() and len(line_stripped) > 5))
    
    print(f"Line: '{line_stripped}' -> is_header={is_header}")
    
    if is_header and line_stripped:
        if current_content:
            content_text = ' '.join(current_content).strip()
            if content_text:
                chunks.append({
                    'section': current_section,
                    'content': content_text
                })
        current_section = line_stripped.lstrip('#').strip()
        current_content = []
    elif line_stripped:
        current_content.append(line_stripped)

if current_content:
    content_text = ' '.join(current_content).strip()
    if content_text:
        chunks.append({
            'section': current_section,
            'content': content_text
        })

print(f"\nTotal chunks: {len(chunks)}")
for chunk in chunks:
    print(f"  {chunk['section']}: {chunk['content'][:50]}...")
