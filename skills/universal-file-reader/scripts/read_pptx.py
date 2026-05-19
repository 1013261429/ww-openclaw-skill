#!/usr/bin/env python3
"""
Read PPTX file and extract text content.
Usage: python read_pptx.py <file_path>
Output: JSON with slides text, notes, shapes info
"""
import sys
import json

def read_pptx(file_path):
    """Extract text from PPTX file."""
    try:
        from pptx import Presentation
        
        prs = Presentation(file_path)
        
        slides = []
        full_text = []
        
        for i, slide in enumerate(prs.slides, 1):
            slide_text = []
            shapes_info = []
            
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    slide_text.append(shape.text.strip())
                    shapes_info.append({
                        "type": shape.shape_type,
                        "text": shape.text.strip()[:200]  # Limit preview
                    })
            
            slide_content = '\n'.join(slide_text)
            slides.append({
                "slide": i,
                "text": slide_content,
                "shapes_count": len(shapes_info),
                "shapes": shapes_info
            })
            full_text.append(slide_content)
        
        all_text = '\n\n--- Slide Break ---\n\n'.join(full_text)
        
        return {
            "success": True,
            "format": "pptx",
            "file": file_path,
            "slides": slides,
            "text": all_text,
            "slide_count": len(slides),
            "total_chars": len(all_text)
        }
        
    except ImportError:
        return {
            "success": False,
            "error": "python-pptx not installed. Install: pip install python-pptx",
            "format": "pptx"
        }
    except Exception as e:
        return {"success": False, "error": str(e), "format": "pptx"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python read_pptx.py <file_path>", file=sys.stderr)
        sys.exit(1)
    
    result = read_pptx(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))