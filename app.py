
import streamlit as st
import pandas as pd
from datetime import date
from io import BytesIO

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: #f4f7fc;
}
[data-testid="stSidebar"] {
    background: #102542;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #102542;
}
.subtitle {
    color: #64748b;
    font-size: 15px;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATA INITIALIZATION ----------------
if "transactions" not in st.session_state:
    st.session_state.transactions = pd.DataFrame(
        columns=[
            "ID", "Date", "Type",
            "Category", "Description", "Amount"
        ]
    )

df = st.session_state.transactions

CATEGORIES = [
    "Salary", "Business", "Freelance",
    "Food", "Transport", "Shopping",
    "Bills", "Education", "Health",
    "Entertainment", "Other"
]

# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">💎 Smart Expense Tracker</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Your personal finance management dashboard</div>',
    unsafe_allow_html=True
)
st.write("")

# ---------------- SIDEBAR: ADD TRANSACTION ----------------
st.sidebar.title("💰 Manage Finance")
st.sidebar.markdown("### Add New Transaction")

with st.sidebar.form("add_transaction", clear_on_submit=True):
    trans_type = st.selectbox(
        "Transaction Type",
        ["Income", "Expense"]
    )

    trans_date = st.date_input(
        "Transaction Date",
        value=date.today()
    )

    category = st.selectbox(
        "Category",
        CATEGORIES
    )

    description = st.text_input(
        "Description",
        placeholder="Enter details..."
    )

    amount = st.number_input(
        "Amount (PKR)",
        min_value=1.0,
        value=100.0,
        step=100.0
    )

    add_button = st.form_submit_button(
        "➕ Add Transaction",
        use_container_width=True
    )

    if add_button:
        new_id = (
            int(df["ID"].max()) + 1
            if not df.empty else 1
        )

        new_transaction = pd.DataFrame([{
            "ID": new_id,
            "Date": pd.to_datetime(trans_date),
            "Type": trans_type,
            "Category": category,
            "Description": description,
            "Amount": float(amount)
        }])

        st.session_state.transactions = pd.concat(
            [df, new_transaction],
            ignore_index=True
        )
        st.rerun()

# ---------------- EDIT / DELETE ----------------
st.sidebar.divider()
st.sidebar.markdown("### ✏️ Edit or Delete")

if not df.empty:
    selected_id = st.sidebar.selectbox(
        "Select Transaction ID",
        df["ID"].tolist()
    )

    selected = df[df["ID"] == selected_id].iloc[0]

    with st.sidebar.expander("Edit Transaction"):
        with st.form("edit_transaction"):
            edit_type = st.selectbox(
                "Type",
                ["Income", "Expense"],
                index=["Income", "Expense"].index(selected["Type"])
            )

            edit_date = st.date_input(
                "Date",
                value=pd.to_datetime(selected["Date"]).date()
            )

            edit_category = st.selectbox(
                "Category",
                CATEGORIES,
                index=CATEGORIES.index(selected["Category"])
            )

            edit_description = st.text_input(
                "Description",
                value=str(selected["Description"])
            )

            edit_amount = st.number_input(
                "Amount",
                min_value=1.0,
                value=float(selected["Amount"])
            )

            save_edit = st.form_submit_button(
                "Save Changes",
                use_container_width=True
            )

            if save_edit:
                idx = st.session_state.transactions.index[
                    st.session_state.transactions["ID"] == selected_id
                ][0]

                st.session_state.transactions.loc[
                    idx, ["Date", "Type", "Category",
                          "Description", "Amount"]
                ] = [
                    pd.to_datetime(edit_date),
                    edit_type,
                    edit_category,
                    edit_description,
                    float(edit_amount)
                ]

                st.success("Transaction updated!")
                st.rerun()

    if st.sidebar.button(
        "🗑️ Delete Selected Transaction",
        use_container_width=True
    ):
        st.session_state.transactions = (
            st.session_state.transactions[
                st.session_state.transactions["ID"] != selected_id
            ].reset_index(drop=True)
        )
        st.rerun()

else:
    st.sidebar.info("No transactions available.")

# ---------------- FILTERS ----------------
df = st.session_state.transactions.copy()

st.subheader("📊 Financial Overview")

if not df.empty:
    df["Date"] = pd.to_datetime(df["Date"])

    min_date = df["Date"].min().date()
    max_date = df["Date"].max().date()

    c1, c2 = st.columns(2)

    with c1:
        start_date = st.date_input(
            "From Date",
            value=min_date,
            key="start_filter"
        )

    with c2:
        end_date = st.date_input(
            "To Date",
            value=max_date,
            key="end_filter"
        )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        st.stop()

    filtered = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date)
    ].copy()

else:
    filtered = df.copy()

# ---------------- FINANCIAL CALCULATIONS ----------------
income = filtered.loc[
    filtered["Type"] == "Income", "Amount"
].sum()

expenses = filtered.loc[
    filtered["Type"] == "Expense", "Amount"
].sum()

balance = income - expenses

savings_rate = (
    (balance / income) * 100 if income > 0 else 0
)

# ---------------- METRIC CARDS ----------------
m1, m2, m3, m4 = st.columns(4)

m1.metric("💚 Total Income", f"Rs. {income:,.0f}")
m2.metric("🔴 Total Expenses", f"Rs. {expenses:,.0f}")
m3.metric("💎 Net Balance", f"Rs. {balance:,.0f}")
m4.metric("📈 Savings Rate", f"{savings_rate:.1f}%")

st.divider()

# ---------------- CHARTS ----------------
left, right = st.columns(2)

with left:
    st.subheader("Income vs Expenses")

    comparison = pd.DataFrame({
        "Amount": [income, expenses]
    }, index=["Income", "Expenses"])

    st.bar_chart(comparison)

with right:
    st.subheader("Expenses by Category")

    expense_data = filtered[
        filtered["Type"] == "Expense"
    ]

    if not expense_data.empty:
        category_data = (
            expense_data.groupby("Category")["Amount"]
            .sum()
            .sort_values(ascending=False)
        )

        st.bar_chart(category_data)
    else:
        st.info("No expense data available.")

st.divider()

# ---------------- TRANSACTION HISTORY ----------------
st.subheader("📋 Transaction History")

if not filtered.empty:
    search = st.text_input(
        "🔍 Search description or category"
    )

    display_df = filtered.copy()

    if search:
        mask = (
            display_df["Description"].astype(str).str.contains(
                search, case=False, na=False
            ) |
            display_df["Category"].astype(str).str.contains(
                search, case=False, na=False
            )
        )
        display_df = display_df[mask]

    display_df = display_df.sort_values(
        "Date", ascending=False
    )

    st.dataframe(
        display_df.drop(columns=["ID"]),
        use_container_width=True,
        hide_index=True
    )

    # CSV download
    csv_data = display_df.drop(columns=["ID"]).to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label="📥 Download CSV Report",
        data=csv_data,
        file_name="expense_report.csv",
        mime="text/csv"
    )

else:
    st.info(
        "No transactions found. Add your first transaction "
        "using the sidebar."
    )

# ---------------- FOOTER ----------------
st.divider()
st.caption(
    "Smart Expense Tracker | Built with Python & Streamlit | PKR"
)
