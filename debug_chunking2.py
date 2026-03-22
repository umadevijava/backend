#!/usr/bin/env python
"""Debug chunking on actual paris.txt"""

from pathlib import Path

with open('data/paris.txt', 'r', encoding='utf-8') as f:
    text = f.read()

print(f"Total chars: {len(text)}")
print(f"Total lines: {len(text.split(chr(10)))}")

# Simulate the chunk processing
lines = text.split('\n')
chunks = []
current_section = "General"
current_content = []

# Print first 20 lines with detection
for i, line in enumerate(lines[:20]):
    line_stripped = line.strip()
    is_header = (line_stripped.startswith('#') or 
                (line_stripped and line_stripped.isupper() and len(line_stripped) > 5))
    
    print(f"Line {i}: '{line_stripped[:40]}...' (len={len(line_stripped)}, is_header={is_header})")
    
    if is_header and line_stripped:
        if current_content:
            content_text = ' '.join(current_content).strip()
            if content_text:
                chunks.append({
                    'section': current_section,
                    'content': content_text
                })
                print(f"  -> Saved section '{current_section}' with {len(current_content)} lines")
        current_section = line_stripped.lstrip('#').strip()
        current_content = []
        print(f"  -> New section: '{current_section}'")
    elif line_stripped:
        current_content.append(line_stripped)
        print(f"  -> Added to content ({len(current_content)} lines so far)")

# Save last
if current_content:
    content_text = ' '.join(current_content).strip()
    if content_text:
        chunks.append({
            'section': current_section,
            'content': content_text
        })

print(f"\nTotal chunks: {len(chunks)}")
for chunk in chunks[:5]:
    print(f"  {chunk['section']}: {chunk['content'][:50]}...")
