# Missing Value Detector

A Streamlit tool to detect and summarize missing values from any uploaded CSV.

## Features
- Upload any CSV
- KPI summary: rows, columns, missing cells, missing %
- Column-wise missing report with data type and recommended action
- List of rows containing missing values
- Bar chart of missing counts per column
- Auto-clean preview (median for numeric, mode for text)
- Download cleaned CSV

## Run Locally
pip install -r requirements.txt
streamlit run app.py
