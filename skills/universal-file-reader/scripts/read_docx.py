#!/usr/bin/env python3
"""
Read DOCX file and extract text content.
Usage: python read_docx.py <file_path>
Output: JSON with text, paragraphs, tables info
"""
import sys
import json
import zipfile
from xml.etree import ElementTree as ET

def read_docx(file_path):
    """Extract text from DOCX file."""
    try:
        doc = zipfile.ZipFile(file_path)
        xml = doc.read('word/document.xml')
        root = ET.fromstring(xml)
        
        ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
        
        paragraphs = []
        full_text = []
        
        for p in root.findall('.//w:p', ns):
            p_text = []
            for t in p.findall('.//w:t', ns):
                if t.text:
                    p_text.append(t.text)
            if p_text:
                text = ''.join(p_text)
                paragraphs.append(text)
                full_text.append(text)
        
        return {
            "success": True,
            "format": "docx",
            "paragraphs": paragraphs,
            "text": '\n'.join(full_text),
            "paragraph_count": len(paragraphs),
            "char_count": len(''.join(full_text))
        }
    except Exception as e:
        return {"success": False, "error": str(e), "format": "docx"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python read_docx.py <file_path>", file=sys.stderr)
        sys.exit(1)
    
    result = read_docx(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
