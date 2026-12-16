import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Missing Value Detector", layout="wide")
st.title("🔍 Missing Value Detector")
st.markdown("Upload any CSV file to detect, summarize, and inspect missing values.")

uploaded = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded is None:
    st.info("⬆️ Please upload a CSV file to begin analysis.")
    st.stop()

try:
    df = pd.read_csv(uploaded, encoding="latin1")
except Exception as e:
    st.error(f"Could not read the file: {e}")
    st.stop()

st.success(f"File loaded ✅  ({df.shape[0]:,} rows × {df.shape[1]} columns)")

# -----------------------------
# Overall summary
# -----------------------------
total_cells = df.size
total_missing = int(df.isna().sum().sum())
total_rows = len(df)
total_cols = len(df.columns)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rows", f"{total_rows:,}")
c2.metric("Columns", f"{total_cols}")
c3.metric("Total Missing Cells", f"{total_missing:,}")
c4.metric("Missing %", f"{(total_missing / total_cells * 100):.2f}%")

st.divider()

# -----------------------------
# Column-wise missing report
# -----------------------------
missing = df.isna().sum().reset_index()
missing.columns = ["Column", "Missing_Count"]
missing["Missing_%"] = (missing["Missing_Count"] / total_rows * 100).round(2)
missing["Data_Type"] = [str(df[col].dtype) for col in missing["Column"]]

def recommend(col):
    pct = missing.loc[missing["Column"] == col, "Missing_%"].values[0]
    if pct == 0:
        return "No action"
    if pct > 50:
        return "Drop column"
    if df[col].dtype == "object":
        return "Fill with mode / Unknown"
    return "Fill with mean/median"

missing["Action_Recommended"] = missing["Column"].apply(recommend)

st.subheader("📋 Column-wise Missing Value Report")
st.dataframe(
    missing.sort_values("Missing_Count", ascending=False),
    use_container_width=True
)

# -----------------------------
# Columns & rows with missing values
# -----------------------------
cols_with_missing = missing[missing["Missing_Count"] > 0]["Column"].tolist()

if cols_with_missing:
    st.subheader("⚠️ Columns Containing Missing Values")
    st.write(cols_with_missing)

    df_missing_rows = df[df.isna().any(axis=1)].copy()
    df_missing_rows["_Total_Missing_In_Row"] = df.isna().sum(axis=1)[df.isna().any(axis=1)]

    st.subheader("🧾 Rows with Missing Values (first 50)")
    st.dataframe(df_missing_rows.head(50), use_container_width=True)

    # Bar chart
    st.subheader("📊 Missing Values by Column")
    chart_df = missing[missing["Missing_Count"] > 0].set_index("Column")["Missing_Count"]
    st.bar_chart(chart_df)

    # -----------------------------
    # Auto-clean preview
    # -----------------------------
    st.subheader("🧹 Quick Auto-Clean (Preview)")
    st.markdown("Numeric columns → filled with **median**; text columns → filled with **mode** (or `Unknown`).")

    cleaned = df.copy()
    for col in cols_with_missing:
        if pd.api.types.is_numeric_dtype(cleaned[col]):
            cleaned[col] = cleaned[col].fillna(cleaned[col].median())
        else:
            modes = cleaned[col].mode()
            fill_val = modes.iloc[0] if not modes.empty else "Unknown"
            cleaned[col] = cleaned[col].fillna(fill_val)

    st.dataframe(cleaned.head(20), use_container_width=True)

    st.download_button(
        "⬇️ Download Auto-Cleaned CSV",
        cleaned.to_csv(index=False).encode("utf-8"),
        "cleaned_dataset.csv",
        "text/csv"
    )
else:
    st.success("🎉 No missing values found in this dataset!")
