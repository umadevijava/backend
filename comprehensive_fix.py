#!/usr/bin/env python3
"""Comprehensive fix for escaped characters in Python files"""

import os
import re

def comprehensive_fix(filepath):
    """Comprehensively fix all escape sequence issues"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original = content
    
    # Fix 1: Replace escaped triple quotes
    content = content.replace('\\\"\\\"\\\"', '"""')
    
    # Fix 2: Replace multiple consecutive \n with just newline
    content = re.sub(r'\\n\\n', '\n\n', content)
    
    # Fix 3: Replace remaining \n at end of lines 
    content = re.sub(r'\\n\s*$', '\n', content)
    
    # Fix 4: Replace \n before closing parenthesis or brace  
    content = re.sub(r'\)\\n\n', ')\n\n', content)
    
    # Fix 5: Replace \n in middle of code
    content = re.sub(r'def\s+(\w+).*\\n\n', r'def \1...\n\n', content) if 'def ' not in content else content
    
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✓ Fixed: {filepath}")
        return True
    else:
        print(f"- No changes needed: {filepath}")
        return False

# List of files
files = [
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\config\\rag_config.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\evaluation.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\orchestrator.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\data_ingestion.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\chunking.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\embeddings.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\vector_database.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\query_expansion.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\services\\rag\\prompt_template.py',
    'd:\\TOURISM_GUIDE_CHATBOT\\backend\\app\\routes\\rag.py',
]

print("Running comprehensive fix...\n")
fixed_count = 0
for filepath in files:
    if os.path.exists(filepath):
        try:
            if comprehensive_fix(filepath):
                fixed_count += 1
        except Exception as e:
            print(f"✗ Error: {filepath} - {str(e)}")
    else:
        print(f"✗ Not found: {filepath}")

print(f"\n{fixed_count} files were updated.")
