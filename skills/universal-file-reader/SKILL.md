---
name: universal-file-reader
description: Universal file reading assistant for extracting text and data from documents, spreadsheets, presentations, PDFs, and images. Use when the user needs to read, parse, or extract content from files including: Word (.docx), Excel (.xlsx/.xls), PDF (.pdf), PowerPoint (.pptx), images with text (OCR), CSV, TXT, JSON, and code files. Triggers on: "read this file", "extract text from", "parse document", "读取文件", "解析文档", "提取内容", "OCR", "识别图片文字".
---

# Universal File Reader

Universal file reading assistant for extracting text and data from various document formats.

## Supported Formats

| Format | Extensions | Method |
|--------|-----------|--------|
| Word | .docx | XML parsing (built-in) |
| Excel | .xlsx, .xls | pandas |
| PDF | .pdf | pdfplumber / PyPDF2 |
| PowerPoint | .pptx | python-pptx |
| Image OCR | .png, .jpg, .jpeg, .tiff | pytesseract |
| Text/CSV/JSON | .txt, .csv, .json, .md | Native read |
| Code files | .py, .js, .html, .xml, etc. | Native read |

## Quick Usage

When user sends a file, follow this workflow:

1. **Identify format** from file extension
2. **Choose method** based on format (see table above)
3. **Extract content** using appropriate script or tool
4. **Present results** with summary + key content preview

### File Reading by Format

#### Word (.docx)
```bash
python3 scripts/read_docx.py <file_path>
```
- Returns: paragraphs, full text, counts
- No external dependencies

#### Excel (.xlsx/.xls)
```bash
python3 scripts/read_excel.py <file_path> [--sheet <sheet_name>]
```
- Returns: sheet names, data preview, column info
- For large files (>1000 rows), returns first 10 rows as preview

#### PDF (.pdf)
```bash
python3 scripts/read_pdf.py <file_path> [--page <page_number>]
```
- Tries pdfplumber first (better for tables), falls back to PyPDF2
- Returns: page-by-page text, metadata

#### PowerPoint (.pptx)
```bash
python3 scripts/read_pptx.py <file_path>
```
- Returns: slide-by-slide text, shape info

#### Image OCR
```bash
python3 scripts/read_image_ocr.py <image_path>
```
- Requires: tesseract-ocr + chi_sim language pack
- Returns: extracted text, confidence score

#### Text/CSV/JSON/Code
- Use `read` tool directly (native support)
- No script needed

## Handling Large Files

| Scenario | Strategy |
|----------|----------|
| Excel >1000 rows | Read specific sheet, return preview + summary stats |
| PDF >50 pages | Read specific pages with `--page` or sample pages |
| Large text files | Use `read` with offset/limit |
| Multiple files | Batch process with summaries |

## Dependency Installation

If scripts fail due to missing dependencies:

```bash
pip install pandas openpyxl xlrd pdfplumber PyPDF2 python-pptx

# For OCR only:
pip install pytesseract pillow
apt-get install tesseract-ocr tesseract-ocr-chi-sim  # Linux
```

## Format-Specific Notes

- **.doc (old Word)**: Not supported; convert to .docx first
- **.ppt (old PowerPoint)**: Not supported; convert to .pptx first
- **Scanned PDFs**: Use OCR script instead of read_pdf
- **Password-protected files**: Cannot read; ask user to unlock

## Output Format

All scripts return JSON with standard structure:
```json
{
  "success": true/false,
  "format": "docx|excel|pdf|pptx|image|text",
  "text": "extracted content...",
  "error": "error message if failed"
}
```

For detailed format support info, see [references/format_support.md](references/format_support.md).