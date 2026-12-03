
import streamlit as st
import pandas as pd
from datetime import date

# =====================================
# PAGE CONFIGURATION
# =====================================
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# =====================================
# CUSTOM CSS
# =====================================
st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}
h1, h2, h3 {
    color: #17365d;
}
[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5eaf2;
}
[data-testid="stSidebar"] {
    background-color: #17365d;
}
[data-testid="stSidebar"] * {
    color: white;
}
.stButton button {
    border-radius: 8px;
    font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

# =====================================
# INITIALIZE DATA
# =====================================
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame(
        columns=[
            "ID", "Date", "Type",
            "Category", "Description", "Amount"
        ]
    )

def money(value):
    return f"Rs. {value:,.2f}"

# =====================================
# HEADER
# =====================================
st.title("💰 Smart Expense Tracker")
st.write(
    "Manage your income, expenses and financial performance "
    "in one place."
)

st.divider()

# =====================================
# SIDEBAR: ADD TRANSACTION
# =====================================
st.sidebar.title("💳 Finance Manager")
st.sidebar.subheader("Add New Transaction")

with st.sidebar.form("transaction_form"):
    trans_type = st.selectbox(
        "Transaction Type",
        ["Income", "Expense"]
    )

    trans_date = st.date_input(
        "Date",
        value=date.today()
    )

    category = st.selectbox(
        "Category",
        [
            "Salary", "Business", "Freelance",
            "Food", "Transport", "Shopping",
            "Bills", "Education", "Health",
            "Entertainment", "Other"
        ]
    )

    description = st.text_input(
        "Description",
        placeholder="Enter transaction details"
    )

    amount = st.number_input(
        "Amount (PKR)",
        min_value=0.0,
        value=0.0,
        step=100.0
    )

    submitted = st.form_submit_button(
        "➕ Add Transaction",
        use_container_width=True
    )

    if submitted:
        if amount <= 0:
            st.sidebar.error("Please enter an amount greater than zero.")
        else:
            current = st.session_state.transactions

            new_id = (
                int(current["ID"].max()) + 1
                if not current.empty else 1
            )

            new_row = pd.DataFrame([{
                "ID": new_id,
                "Date": trans_date.isoformat(),
                "Type": trans_type,
                "Category": category,
                "Description": description.strip(),
                "Amount": float(amount)
            }])

            st.session_state.transactions = pd.concat(
                [current, new_row],
                ignore_index=True
            )

            st.sidebar.success("Transaction added successfully!")
            st.rerun()

# =====================================
# LOAD TRANSACTIONS
# =====================================
df = st.session_state.transactions.copy()

# =====================================
# FILTERS
# =====================================
st.subheader("📅 Report Filters")

if not df.empty:
    parsed_dates = pd.to_datetime(df["Date"])

    min_date = parsed_dates.min().date()
    max_date = parsed_dates.max().date()

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input(
            "Start Date",
            value=min_date,
            key="filter_start"
        )

    with col2:
        end_date = st.date_input(
            "End Date",
            value=max_date,
            key="filter_end"
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        st.stop()

    df["ParsedDate"] = parsed_dates

    report = df[
        (df["ParsedDate"].dt.date >= start_date) &
        (df["ParsedDate"].dt.date <= end_date)
    ].copy()

else:
    report = df.copy()

# =====================================
# FINANCIAL SUMMARY
# =====================================
income = report.loc[
    report["Type"] == "Income", "Amount"
].sum()

expenses = report.loc[
    report["Type"] == "Expense", "Amount"
].sum()

balance = income - expenses

savings = (
    balance / income * 100
    if income > 0 else 0
)

st.divider()
st.subheader("📊 Financial Dashboard")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Income", money(income))
c2.metric("Total Expenses", money(expenses))
c3.metric("Net Balance", money(balance))
c4.metric("Savings Rate", f"{savings:.1f}%")

# =====================================
# CHARTS
# =====================================
st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Income vs Expenses")

    chart_data = pd.DataFrame({
        "Amount (PKR)": [income, expenses]
    }, index=["Income", "Expenses"])

    st.bar_chart(chart_data)

with right:
    st.subheader("Expense Categories")

    expense_report = report[
        report["Type"] == "Expense"
    ]

    if not expense_report.empty:
        category_data = (
            expense_report.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(category_data)
    else:
        st.info("No expenses available for this period.")

# =====================================
# TRANSACTION MANAGEMENT
# =====================================
st.divider()
st.subheader("📋 Transaction History")

if not report.empty:

    search = st.text_input(
        "🔍 Search by description or category"
    )

    shown = report.copy()

    if search:
        mask = (
            shown["Description"].astype(str).str.contains(
                search, case=False, na=False
            ) |
            shown["Category"].astype(str).str.contains(
                search, case=False, na=False
            )
        )
        shown = shown[mask]

    st.dataframe(
        shown.drop(columns=["ParsedDate"], errors="ignore")
        .drop(columns=["ID"]),
        use_container_width=True
    )

    # CSV EXPORT
    csv = shown.drop(
        columns=["ParsedDate"], errors="ignore"
    ).drop(columns=["ID"]).to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "📥 Download Excel-compatible CSV",
        data=csv,
        file_name="smart_expense_report.csv",
        mime="text/csv"
    )

else:
    st.info("No transactions yet. Add your first transaction.")

# =====================================
# EDIT AND DELETE
# =====================================
st.divider()
st.subheader("✏️ Edit or Delete Transaction")

all_data = st.session_state.transactions

if not all_data.empty:

    selected_id = st.selectbox(
        "Select Transaction ID",
        all_data["ID"].tolist()
    )

    selected = all_data[
        all_data["ID"] == selected_id
    ].iloc[0]

    with st.expander("Edit Selected Transaction"):

        with st.form("edit_form"):

            edit_type = st.selectbox(
                "Type",
                ["Income", "Expense"],
                index=["Income", "Expense"].index(
                    selected["Type"]
                )
            )

            edit_date = st.date_input(
                "Date",
                value=date.fromisoformat(selected["Date"])
            )

            categories = [
                "Salary", "Business", "Freelance",
                "Food", "Transport", "Shopping",
                "Bills", "Education", "Health",
                "Entertainment", "Other"
            ]

            edit_category = st.selectbox(
                "Category",
                categories,
                index=categories.index(selected["Category"])
            )

            edit_description = st.text_input(
                "Description",
                value=str(selected["Description"])
            )

            edit_amount = st.number_input(
                "Amount",
                min_value=0.01,
                value=float(selected["Amount"])
            )

            update = st.form_submit_button("Save Changes")

            if update:
                index = st.session_state.transactions.index[
                    st.session_state.transactions["ID"] == selected_id
                ][0]

                st.session_state.transactions.loc[
                    index,
                    ["Type", "Date", "Category",
                     "Description", "Amount"]
                ] = [
                    edit_type,
                    edit_date.isoformat(),
                    edit_category,
                    edit_description.strip(),
                    float(edit_amount)
                ]

                st.success("Transaction updated!")
                st.rerun()

    if st.button("🗑️ Delete Selected Transaction"):
        st.session_state.transactions = (
            st.session_state.transactions[
                st.session_state.transactions["ID"] != selected_id
            ].reset_index(drop=True)
        )
        st.success("Transaction deleted!")
        st.rerun()

else:
    st.info("Add a transaction before editing or deleting.")

# =====================================
# FOOTER
# =====================================
st.divider()
st.caption(
    "Smart Expense Tracker | Python & Streamlit | Currency: PKR"
)
