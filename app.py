import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Invoice Follow-up Tracker", layout="wide")

st.title("Invoice Follow-up Tracker")

df = pd.read_csv("data/invoices.csv", delimiter=";")

df["amount"] = (
    df["amount"]
    .astype(str)
    .str.replace(" ", "", regex=False)
    .str.replace(",", ".", regex=False)
)

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

df["due_date"] = pd.to_datetime(df["due_date"])
today = pd.Timestamp(date.today())

df["days_overdue"] = (today - df["due_date"]).dt.days
df["is_overdue"] = (df["days_overdue"] > 0) & (df["status"].str.lower() != "paid")

st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total invoices", len(df))
col2.metric("Open invoices", len(df[df["status"].str.lower() != "paid"]))
col3.metric("Overdue invoices", len(df[df["is_overdue"]]))
col4.metric("Total amount", f"{df['amount'].sum():,.0f} EUR")

st.subheader("Overdue invoices")
st.dataframe(
    df[df["is_overdue"]].sort_values("days_overdue", ascending=False),
    use_container_width=True
)

st.subheader("All invoices")
status_filter = st.multiselect(
    "Filter by status",
    options=sorted(df["status"].unique()),
    default=sorted(df["status"].unique())
)

filtered = df[df["status"].isin(status_filter)]
st.dataframe(filtered, use_container_width=True)