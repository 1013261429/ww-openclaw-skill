#!/usr/bin/env python3
"""
Read Excel file (.xlsx/.xls) and extract data.
Usage: python read_excel.py <file_path> [--sheet <sheet_name>]
Output: JSON with sheet names, data preview, full data
"""
import sys
import json
import argparse

def read_excel(file_path, sheet_name=None):
    """Extract data from Excel file."""
    try:
        import pandas as pd
        
        # Read all sheets or specific sheet
        if sheet_name:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            sheets = {sheet_name: df}
        else:
            sheets = pd.read_excel(file_path, sheet_name=None)
        
        result = {
            "success": True,
            "format": "excel",
            "file": file_path,
            "sheets": {}
        }
        
        for name, df in sheets.items():
            sheet_data = {
                "name": name,
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": df.columns.tolist(),
                "preview": df.head(10).to_dict(orient='records'),
                "full_data": df.to_dict(orient='records') if len(df) <= 1000 else None,
                "full_data_note": "Preview only (1000+ rows)" if len(df) > 1000 else "Full data included"
            }
            result["sheets"][name] = sheet_data
        
        result["sheet_names"] = list(sheets.keys())
        result["total_sheets"] = len(sheets)
        return result
        
    except ImportError:
        return {
            "success": False,
            "error": "pandas not installed. Install: pip install pandas openpyxl",
            "format": "excel"
        }
    except Exception as e:
        return {"success": False, "error": str(e), "format": "excel"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Read Excel file')
    parser.add_argument('file_path', help='Path to Excel file')
    parser.add_argument('--sheet', help='Specific sheet name to read')
    args = parser.parse_args()
    
    result = read_excel(args.file_path, args.sheet)
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
