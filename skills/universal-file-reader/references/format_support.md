# 格式支持详细说明

## 支持的文件格式

| 格式 | 扩展名 | 读取方式 | 依赖库 |
|------|--------|---------|--------|
| Word | .docx | XML解析 | 无（内置zip+xml） |
| Excel | .xlsx, .xls | pandas | pandas, openpyxl, xlrd |
| PDF | .pdf | pdfplumber / PyPDF2 | pdfplumber, PyPDF2 |
| PowerPoint | .pptx | python-pptx | python-pptx |
| 图片OCR | .png, .jpg, .jpeg, .tiff | pytesseract | pytesseract, pillow |
| 文本 | .txt, .csv, .json, .md | 原生读取 | 无 |
| 代码文件 | .py, .js, .html, .css, .xml | 原生读取 | 无 |

## 各格式特性

### Word (.docx)
- 提取所有段落文本
- 保留段落顺序
- 不提取表格内容（需要额外处理）
- 不提取图片

### Excel (.xlsx/.xls)
- 读取所有sheet或指定sheet
- 返回表格数据（字典列表格式）
- 大数据集（>1000行）只返回前10行预览
- 包含列名、行数、列数等元数据

### PDF (.pdf)
- 优先使用pdfplumber（表格识别更好）
- 备用PyPDF2（纯文本提取）
- 支持按页读取或全文档读取
- 返回每页的文本和字符数

### PowerPoint (.pptx)
- 提取每页幻灯片的文本
- 按形状（shape）组织文本
- 不提取图片、动画、备注

### 图片OCR
- 支持中文（chi_sim）和英文
- 返回平均置信度
- 需要系统安装tesseract-ocr

## 安装依赖

```bash
# 基础Python依赖
pip install pandas openpyxl xlrd pdfplumber PyPDF2 python-pptx

# OCR依赖
pip install pytesseract pillow
apt-get install tesseract-ocr tesseract-ocr-chi-sim  # Linux
brew install tesseract  # macOS
```

## 注意事项

1. **旧版格式不支持**: .doc, .ppt, .xls（需先转换为新版格式）
2. **复杂PDF**: 扫描版PDF、图片PDF需要OCR
3. **大文件**: Excel >1000行、PDF >100页建议分页读取
4. **编码问题**: 文本文件建议UTF-8编码