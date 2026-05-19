#!/usr/bin/env python3
"""
Read image and extract text using OCR.
Usage: python read_image_ocr.py <image_path>
Output: JSON with extracted text, confidence info
"""
import sys
import json

def read_image_ocr(image_path):
    """Extract text from image using OCR."""
    try:
        from PIL import Image
        import pytesseract
        
        image = Image.open(image_path)
        
        # OCR with Chinese and English support
        text = pytesseract.image_to_string(image, lang='chi_sim+eng')
        
        # Get confidence data
        data = pytesseract.image_to_data(image, lang='chi_sim+eng', output_type=pytesseract.Output.DICT)
        confidences = [int(c) for c in data['conf'] if int(c) > 0]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        
        return {
            "success": True,
            "format": "image",
            "file": image_path,
            "text": text,
            "char_count": len(text),
            "ocr_confidence": round(avg_confidence, 2),
            "image_size": image.size,
            "image_mode": image.mode
        }
        
    except ImportError:
        return {
            "success": False,
            "error": "OCR libraries not installed. Install: pip install pytesseract pillow",
            "note": "Also need system package: apt-get install tesseract-ocr tesseract-ocr-chi-sim",
            "format": "image"
        }
    except Exception as e:
        return {"success": False, "error": str(e), "format": "image"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python read_image_ocr.py <image_path>", file=sys.stderr)
        sys.exit(1)
    
    result = read_image_ocr(sys.argv[1])
    print(json.dumps(result, ensure_ascii=False, indent=2))
