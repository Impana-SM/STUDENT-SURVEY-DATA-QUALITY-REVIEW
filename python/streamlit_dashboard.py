"""
streamlit_dashboard.py
======================
PROJECT: Student Survey Data Quality Review
PURPOSE: Interactive Streamlit dashboard for exploring raw, cleaned,
         flagged, and data quality report data.
"""

import os
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Student Survey Data Quality Dashboard",
    page_icon="📊",
    layout="wide",
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


@st.cache_data
def load_data():
    df_raw = pd.read_csv(os.path.join(DATA_DIR, "raw_student_survey.csv"))
    df_cleaned = pd.read_csv(os.path.join(DATA_DIR, "cleaned_student_survey.csv"))
    df_flagged = pd.read_csv(os.path.join(DATA_DIR, "rejected_or_flagged_records.csv"))
    df_dq = pd.read_csv(os.path.join(REPORTS_DIR, "data_quality_report.csv"))
    return df_raw, df_cleaned, df_flagged, df_dq


df_raw, df_cleaned, df_flagged, df_dq = load_data()

# Header
st.title("📊 Student Survey Data Quality Review Dashboard")
st.caption("Synthetic Practice Dataset (150 records) — Raw vs. Cleaned Data Quality Overview")

# Sidebar filters
st.sidebar.header("Filters")
departments = sorted(df_cleaned["Department"].dropna().unique().tolist())
selected_depts = st.sidebar.multiselect("Department", departments, default=departments)

sat_order = ["Very Satisfied", "Satisfied", "Neutral", "Dissatisfied", "Very Dissatisfied"]
available_sats = [s for s in sat_order if s in df_cleaned["Satisfaction_Level"].unique()]
selected_sats = st.sidebar.multiselect("Satisfaction Level", available_sats, default=available_sats)

years = sorted(df_cleaned["Year_of_Study"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Year of Study", years, default=years)

search_text = st.sidebar.text_input("Search Student ID or Feedback", "")

# Filter cleaned data
filtered = df_cleaned[
    df_cleaned["Department"].isin(selected_depts)
    & df_cleaned["Satisfaction_Level"].isin(selected_sats)
    & df_cleaned["Year_of_Study"].isin(selected_years)
]

if search_text.strip():
    q = search_text.strip().lower()
    filtered = filtered[
        filtered["Student_ID"].str.lower().str.contains(q, na=False)
        | filtered["Course_Feedback"].str.lower().str.contains(q, na=False)
        | filtered["Department"].str.lower().str.contains(q, na=False)
    ]

# KPIs
tr_raw = pd.to_numeric(df_raw["Teaching_Rating"], errors="coerce")
cfr_raw = pd.to_numeric(df_raw["Campus_Facilities_Rating"], errors="coerce")
invalid_ratings_raw = int(((tr_raw < 1) | (tr_raw > 5) | (cfr_raw < 1) | (cfr_raw > 5)).sum())

col1, col2, col3, col4, col5, col6 = st.columns(6)
col1.metric("Raw Records", len(df_raw))
col2.metric("Cleaned (Filtered)", len(filtered), f"{len(df_cleaned)} total")
col3.metric("Flagged Records", len(df_flagged))
col4.metric("Duplicates Removed", int(df_raw.duplicated().sum()))
col5.metric(
    "Avg Teaching Rating",
    f"{filtered['Teaching_Rating'].mean():.2f}" if len(filtered) else "0.00",
)
col6.metric(
    "Avg Campus Rating",
    f"{filtered['Campus_Facilities_Rating'].mean():.2f}" if len(filtered) else "0.00",
)

st.divider()

# Charts row 1
c1, c2 = st.columns(2)
with c1:
    st.subheader("Data Quality: Before vs. After Cleaning")
    quality_df = pd.DataFrame(
        {
            "Before Cleaning": [
                int(df_raw.isnull().sum().sum()),
                int(df_raw.duplicated().sum()),
                invalid_ratings_raw,
            ],
            "After Cleaning": [
                int(df_cleaned.isnull().sum().sum()),
                0,
                0,
            ],
        },
        index=["Missing Cells", "Duplicate Rows", "Invalid Ratings"],
    )
    st.bar_chart(quality_df)

with c2:
    st.subheader("Missing Values by Column (Raw Data)")
    missing_series = df_raw.isnull().sum()
    missing_series = missing_series[missing_series > 0].sort_values(ascending=False)
    st.bar_chart(missing_series)

# Charts row 2
c3, c4 = st.columns(2)
with c3:
    st.subheader("Department Distribution (Cleaned, Filtered)")
    dept_counts = filtered["Department"].value_counts()
    st.bar_chart(dept_counts)

with c4:
    st.subheader("Satisfaction Level Distribution (Cleaned, Filtered)")
    sat_counts = filtered["Satisfaction_Level"].value_counts().reindex(sat_order, fill_value=0)
    st.bar_chart(sat_counts)

st.divider()

# Data explorer tabs
tab1, tab2, tab3 = st.tabs(["Cleaned Records", "Flagged / Rejected Records", "Data Quality Report"])

with tab1:
    st.dataframe(filtered, use_container_width=True, hide_index=True)

with tab2:
    st.dataframe(df_flagged, use_container_width=True, hide_index=True)

with tab3:
    st.dataframe(df_dq, use_container_width=True, hide_index=True)
