from pathlib import Path
import pandas as pd

def read_tabular_file(uploaded_file):
    name=Path(uploaded_file.name).suffix.lower()
    if name==".csv": return pd.read_csv(uploaded_file)
    if name in (".xlsx",".xls"): return pd.read_excel(uploaded_file)
    raise ValueError("Supported formats: CSV and Excel. PDF/OCR extraction is planned, not implemented.")
