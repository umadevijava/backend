#!/usr/bin/env python3
"""Fix escaped characters in RAG files"""

import os
import re

def fix_escaped_quotes_in_file(filepath):
    """Fix escaped quotes in a Python file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace escaped triple quotes with regular triple quotes
    content = content.replace('\\\"\\\"\\\"', '"""')
    
    # Replace literal \n at end of file with nothing (remove them)
    content = re.sub(r'\\n\s*$', '\n', content)
    
    # Replace literal \n before closing triple quotes or at end of statements
    content = re.sub(r'\)\\n\s*$', ')\n', content)
    content = re.sub(r'\)\\n\n', ')\n\n', content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Fixed: {filepath}")

# List of files to fix
files_to_fix = [
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\config\\rag_config.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\evaluation.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\orchestrator.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\data_ingestion.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\chunking.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\embeddings.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\vector_database.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\query_expansion.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\prompt_template.py',
]

for filepath in files_to_fix:
    if os.path.exists(filepath):
        try:
            fix_escaped_quotes_in_file(filepath)
        except Exception as e:
            print(f"Error fixing {filepath}: {str(e)}")
    else:
        print(f"File not found: {filepath}")

print("\nAll files fixed!")

