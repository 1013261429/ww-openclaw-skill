#!/usr/bin/env python3
"""
Read PDF file and extract text content.
Usage: python read_pdf.py <file_path> [--page <page_number>]
Output: JSON with text, pages info, metadata
"""
import sys
import json
import argparse

def read_pdf(file_path, page_num=None):
    """Extract text from PDF file."""
    results = []
    
    # Try pdfplumber first (better for tables/complex layouts)
    try:
        import pdfplumber
        with pdfplumber.open(file_path) as pdf:
            metadata = {
                "pages": len(pdf.pages),
                "file": file_path
            }
            
            pages = []
            start_page = page_num - 1 if page_num else 0
            end_page = page_num if page_num else len(pdf.pages)
            
            for i in range(start_page, end_page):
                if i >= len(pdf.pages):
                    break
                page = pdf.pages[i]
                text = page.extract_text() or ""
                pages.append({
                    "page": i + 1,
                    "text": text,
                    "chars": len(text),
                    "tables": len(page.extract_tables() or [])
                })
            
            all_text = '\n'.join([p["text"] for p in pages])
            
            return {
                "success": True,
                "format": "pdf",
                "method": "pdfplumber",
                "metadata": metadata,
                "pages": pages,
                "text": all_text,
                "total_chars": len(all_text)
            }
    except ImportError:
        results.append("pdfplumber not available")
    except Exception as e:
        results.append(f"pdfplumber failed: {e}")
    
    # Fallback to PyPDF2
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        metadata = {
            "pages": len(reader.pages),
            "file": file_path
        }
        
        pages = []
        start_page = page_num - 1 if page_num else 0
        end_page = page_num if page_num else len(reader.pages)
        
        for i in range(start_page, end_page):
            if i >= len(reader.pages):
                break
            page = reader.pages[i]
            text = page.extract_text() or ""
            pages.append({
                "page": i + 1,
                "text": text,
                "chars": len(text)
            })
        
        all_text = '\n'.join([p["text"] for p in pages])
        
        return {
            "success": True,
            "format": "pdf",
            "method": "PyPDF2",
            "metadata": metadata,
            "pages": pages,
            "text": all_text,
            "total_chars": len(all_text)
        }
    except ImportError:
        results.append("PyPDF2 not available")
    except Exception as e:
        results.append(f"PyPDF2 failed: {e}")
    
    return {
        "success": False,
        "error": "; ".join(results) + ". Install: pip install pdfplumber PyPDF2",
        "format": "pdf"
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Read PDF file')
    parser.add_argument('file_path', help='Path to PDF file')
    parser.add_argument('--page', type=int, help='Specific page number to read')
    args = parser.parse_args()
    
    result = read_pdf(args.file_path, args.page)
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
