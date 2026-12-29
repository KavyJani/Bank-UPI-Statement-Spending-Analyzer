from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from analyzer import clean_transactions, find_spending_spikes, generate_insights

st.set_page_config(page_title="Bank/UPI Spending Analyzer", page_icon="💸", layout="wide")

st.title("💸 Bank / UPI Statement Spending Analyzer")
st.caption("Upload a transaction CSV to auto-categorize expenses, track monthly burn, and spot unusual spikes.")

with st.sidebar:
    st.header("Data Input")
    uploaded = st.file_uploader("Upload CSV statement", type=["csv"])
    use_sample = st.checkbox("Use built-in sample statement", value=uploaded is None)
    z_threshold = st.slider(
        "Spike sensitivity (z-score)", min_value=0.5, max_value=3.0, value=1.5, step=0.1
    )
    st.markdown(
        "**Expected CSV columns:** `Date`, `Description`, `Amount`, and optional `Type` (`Debit`/`Credit`)."
    )

raw_df = None
if uploaded is not None:
    raw_df = pd.read_csv(uploaded)
elif use_sample:
    sample_path = Path("sample_statement.csv")
    if sample_path.exists():
        raw_df = pd.read_csv(sample_path)
    else:
        st.error("sample_statement.csv not found. Please upload a CSV file.")

if raw_df is None:
    st.info("Upload a CSV statement or enable the sample dataset in the sidebar to begin.")
    st.stop()

try:
    df = clean_transactions(raw_df)
except ValueError as err:
    st.error(str(err))
    st.stop()

debits = df[df["type"] == "Debit"]
credits = df[df["type"] == "Credit"]
total_spend = debits["amount"].sum()
total_income = credits["amount"].sum()
net_cashflow = total_income - total_spend
num_months = max(debits["month"].nunique(), 1)
monthly_burn = total_spend / num_months

spikes = find_spending_spikes(df, z_threshold=z_threshold)

# --- Top KPIs ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Income", f"₹{total_income:,.0f}")
c2.metric("Total Spend", f"₹{total_spend:,.0f}")
c3.metric("Avg Monthly Burn", f"₹{monthly_burn:,.0f}")
c4.metric("Net Cashflow", f"₹{net_cashflow:,.0f}", delta=f"{len(spikes)} spikes flagged")

# --- Insights Summary Box ---
st.subheader("Key Insights")
insights = generate_insights(df, spikes)
with st.container(border=True):
    for point in insights:
        st.markdown(f"- {point}")

# --- Interactive Charts ---
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Spending by Category")
    cat_summary = (
        debits.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
    )
    fig_cat = px.pie(
        cat_summary,
        names="category",
        values="amount",
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    st.plotly_chart(fig_cat, use_container_width=True)

with col_right:
    st.subheader("Monthly Burn Trend")
    monthly_summary = (
        debits.groupby("month", as_index=False)["amount"].sum().sort_values("month")
    )
    fig_month = px.bar(
        monthly_summary,
        x="month",
        y="amount",
        text_auto=".2s",
        labels={"month": "Month", "amount": "Spend (₹)"},
    )
    st.plotly_chart(fig_month, use_container_width=True)

# --- Unusual Spikes Table ---
st.subheader("Flagged Unusual Spending Spikes")
if spikes.empty:
    st.success("No unusual spikes detected at the current sensitivity.")
else:
    st.dataframe(
        spikes[["date", "description", "category", "amount", "baseline_avg"]],
        use_container_width=True,
        hide_index=True,
    )

# --- Full Categorized Transactions ---
with st.expander("View All Categorized Transactions"):
    st.dataframe(
        df[["date", "description", "category", "type", "amount"]],
        use_container_width=True,
        hide_index=True,
    )
