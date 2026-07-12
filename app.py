import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Business Process Dashboard", layout="wide")

st.title("Invoice Follow-up Tracker")

df = pd.read_csv("data/invoices.csv", delimiter=";")

df["amount"] = (
    df["amount"].astype(str)
    .str.replace(" ", "", regex=False)
    .str.replace("€", "", regex=False)
    .str.replace(",", "", regex=False)
)
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
df["due_date"] = pd.to_datetime(df["due_date"])

today = pd.Timestamp(date.today())
df["days_overdue"] = (today - df["due_date"]).dt.days
df["is_overdue"] = (df["days_overdue"] > 0) & (df["status"].str.lower() != "paid")

st.sidebar.header("Filters")
owner_options = sorted(df["owner"].dropna().unique())
status_options = sorted(df["status"].dropna().unique())
vendor_options = sorted(df["vendor"].dropna().unique())

selected_owners = st.sidebar.multiselect(
    "Owner",
    options=owner_options,
    default=owner_options
)

selected_statuses = st.sidebar.multiselect(
    "Status",
    options=status_options,
    default=status_options
)

selected_vendors = st.sidebar.multiselect(
    "Vendor",
    options=vendor_options,
    default=vendor_options
)

filtered_df = df[
    df["owner"].isin(selected_owners)
    & df["status"].isin(selected_statuses)
    & df["vendor"].isin(selected_vendors)
]

st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total invoices", len(filtered_df))
col2.metric(
    "Open invoices",
    len(filtered_df[filtered_df["status"].str.lower() != "paid"])
)
col3.metric(
    "Overdue invoices",
    len(filtered_df[filtered_df["is_overdue"]])
)
col4.metric(
    "Total amount",
    f"{filtered_df['amount'].sum():,.0f} EUR"
)

st.subheader("Owner workload")
open_invoices = filtered_df[
    filtered_df["status"].str.lower() != "paid"
]
owner_workload = (
    open_invoices
    .groupby("owner")
    .size()
    .sort_values(ascending=False)
)
st.bar_chart(owner_workload, sort=False)

st.subheader("Status distribution")
status_distribution = (
    filtered_df
    .groupby("status")
    .size()
    .sort_values(ascending=False)
)
st.bar_chart(status_distribution)

st.subheader("Overdue invoices")
st.dataframe(
    filtered_df[filtered_df["is_overdue"]]
    .sort_values("days_overdue", ascending=False),
    use_container_width=True,
    column_config={
        "amount": st.column_config.NumberColumn(format="%.2f")
    }
)

st.subheader("All invoices")
st.dataframe(
    filtered_df,
    use_container_width=True,
    column_config={
        "amount": st.column_config.NumberColumn(format="%.2f")
    }
)