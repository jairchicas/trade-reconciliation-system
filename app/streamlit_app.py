import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page setup
st.set_page_config(
    page_title="Trade Reconciliation Dashboard",
    layout="wide"
)

st.title("Trade Reconciliation & Exception Monitoring Dashboard")

st.write(
    "This dashboard analyzes the BenchRec cash reconciliation dataset by grouping "
    "transactions by matchId, comparing A-side and B-side transaction totals, and "
    "identifying matched and exception groups."
)

# File path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA = PROJECT_ROOT / "data" / "raw"
train_path = RAW_DATA / "BenchRec_cash_v1.0_train.csv"

# Load data
df = pd.read_csv(train_path)

# Debugging section removed for final dashboard

# Check required BenchRec columns
required_columns = ["matchId", "A_amount", "B_amount"]

missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()

# Convert amounts to numeric
df["A_amount_numeric"] = pd.to_numeric(df["A_amount"], errors="coerce")
df["B_amount_numeric"] = pd.to_numeric(df["B_amount"], errors="coerce")

# Create record count indicators before filling missing values
df["A_record_count"] = df["A_amount_numeric"].notna().astype(int)
df["B_record_count"] = df["B_amount_numeric"].notna().astype(int)

# Fill missing amount values with 0 for group calculations
df["A_amount_numeric"] = df["A_amount_numeric"].fillna(0)
df["B_amount_numeric"] = df["B_amount_numeric"].fillna(0)

# Group by matchId
grouped = df.groupby("matchId", as_index=False).agg(
    a_total_amount=("A_amount_numeric", "sum"),
    b_total_amount=("B_amount_numeric", "sum"),
    a_record_count=("A_record_count", "sum"),
    b_record_count=("B_record_count", "sum")
)

# Calculate reconciliation logic
grouped["amount_difference"] = grouped["a_total_amount"] - grouped["b_total_amount"]
grouped["absolute_amount_difference"] = grouped["amount_difference"].abs()

grouped["has_a_and_b_records"] = (
    (grouped["a_record_count"] > 0) &
    (grouped["b_record_count"] > 0)
)

# Tolerance means small rounding differences are accepted
tolerance = 0.01

grouped["amount_matches_exactly"] = grouped["absolute_amount_difference"] <= tolerance

grouped["reconciliation_status"] = grouped.apply(
    lambda row: "Matched"
    if row["has_a_and_b_records"] and row["amount_matches_exactly"]
    else "Exception",
    axis=1
)

# Metrics
total_groups = len(grouped)
matched_groups = (grouped["reconciliation_status"] == "Matched").sum()
exception_groups = (grouped["reconciliation_status"] == "Exception").sum()
match_rate = matched_groups / total_groups if total_groups > 0 else 0

st.header("Key Reconciliation Metrics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Match Groups", f"{total_groups:,}")
col2.metric("Matched Groups", f"{matched_groups:,}")
col3.metric("Exception Groups", f"{exception_groups:,}")
col4.metric("Match Rate", f"{match_rate:.2%}")

# Summary table
st.header("Summary Table")

summary_df = pd.DataFrame({
    "metric": [
        "Total match groups",
        "Groups with A and B records",
        "Valid exact amount matches",
        "Matched groups",
        "Exception groups",
        "Match rate",
        "Average absolute amount difference",
        "Maximum absolute amount difference"
    ],
    "value": [
        f"{total_groups:,}",
        f"{grouped['has_a_and_b_records'].sum():,}",
        f"{grouped['amount_matches_exactly'].sum():,}",
        f"{matched_groups:,}",
        f"{exception_groups:,}",
        f"{match_rate:.2%}",
        f"{grouped['absolute_amount_difference'].mean():,.2f}",
        f"{grouped['absolute_amount_difference'].max():,.2f}"
    ]
})

st.dataframe(summary_df, use_container_width=True)

# Matched vs Exception chart
st.header("Matched vs Exception Groups")

status_counts = grouped["reconciliation_status"].value_counts().reset_index()
status_counts.columns = ["reconciliation_status", "count"]

fig_status = px.bar(
    status_counts,
    x="reconciliation_status",
    y="count",
    text="count",
    title="Matched vs Exception Groups"
)

st.plotly_chart(fig_status, use_container_width=True)

# Amount difference distribution
st.header("Amount Difference Distribution")

fig_amount = px.histogram(
    grouped,
    x="absolute_amount_difference",
    nbins=50,
    title="Distribution of Absolute Amount Differences"
)

st.plotly_chart(fig_amount, use_container_width=True)

# Top exception groups
st.header("Top Exception Groups")

top_exceptions = grouped[grouped["reconciliation_status"] == "Exception"].sort_values(
    by="absolute_amount_difference",
    ascending=False
).head(20)

st.dataframe(top_exceptions, use_container_width=True)

# Filter section
st.header("Filter Reconciliation Results")

status_filter = st.selectbox(
    "Select reconciliation status:",
    ["All", "Matched", "Exception"]
)

if status_filter == "All":
    filtered_df = grouped
else:
    filtered_df = grouped[grouped["reconciliation_status"] == status_filter]

st.write(f"Showing {len(filtered_df):,} records")
st.dataframe(filtered_df, use_container_width=True)

# Project explanation
st.header("Project Explanation")

st.write(
    "The reconciliation logic groups transactions by matchId, calculates total A-side "
    "and B-side amounts, checks whether both sides exist, and flags records as matched "
    "when the amount difference is within the accepted tolerance. Groups that do not "
    "contain both sides or have large amount differences are marked as exceptions."
)