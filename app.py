
import streamlit as st
import pandas as pd
from datetime import date
import plotly.express as px

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Initialize data
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame(
        columns=["Date", "Type", "Category", "Description", "Amount"]
    )

st.title("💰 Smart Expense Tracker")
st.caption("Manage your income and expenses easily")

# Sidebar
st.sidebar.header("Add Transaction")

transaction_type = st.sidebar.selectbox(
    "Transaction Type",
    ["Income", "Expense"]
)

transaction_date = st.sidebar.date_input(
    "Date", date.today()
)

category = st.sidebar.selectbox(
    "Category",
    ["Salary", "Business", "Food", "Transport",
     "Shopping", "Bills", "Education", "Other"]
)

description = st.sidebar.text_input("Description")

amount = st.sidebar.number_input(
    "Amount (PKR)", min_value=0.0, step=100.0
)

if st.sidebar.button("Add Transaction"):
    if amount > 0:
        new_row = pd.DataFrame([{
            "Date": transaction_date,
            "Type": transaction_type,
            "Category": category,
            "Description": description,
            "Amount": amount
        }])

        st.session_state.transactions = pd.concat(
            [st.session_state.transactions, new_row],
            ignore_index=True
        )
        st.sidebar.success("Transaction added!")
    else:
        st.sidebar.error("Enter an amount greater than zero.")

# Calculate totals
df = st.session_state.transactions

income = df.loc[df["Type"] == "Income", "Amount"].sum()
expenses = df.loc[df["Type"] == "Expense", "Amount"].sum()
balance = income - expenses

# Dashboard
st.subheader("Financial Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Income", f"Rs. {income:,.0f}")
col2.metric("Total Expenses", f"Rs. {expenses:,.0f}")
col3.metric("Current Balance", f"Rs. {balance:,.0f}")

st.divider()

# Charts
if not df.empty:
    st.subheader("Expense Analysis")

    expense_df = df[df["Type"] == "Expense"]

    if not expense_df.empty:
        fig = px.pie(
            expense_df,
            names="Category",
            values="Amount",
            title="Expenses by Category",
            hole=0.4
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Transaction History")

    st.dataframe(df, use_container_width=True)

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Transactions CSV",
        data=csv,
        file_name="transactions.csv",
        mime="text/csv"
    )

    if st.button("Clear All Transactions"):
        st.session_state.transactions = pd.DataFrame(
            columns=["Date", "Type", "Category", "Description", "Amount"]
        )
        st.rerun()

else:
    st.info("No transactions yet. Add your first transaction from the sidebar.")

st.divider()
st.caption("Smart Expense Tracker | Built with Python and Streamlit")
