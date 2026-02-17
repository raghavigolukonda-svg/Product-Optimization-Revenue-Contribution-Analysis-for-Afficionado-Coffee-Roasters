import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Afficionado Coffee Analytics", layout="wide")

st.title("☕ Afficionado Coffee Roasters")
st.subheader("Product Optimization & Revenue Intelligence Dashboard")

# ---------------------------
# LOAD DATA
# ---------------------------
df = pd.read_excel(r"coffe.xlsx")


df["revenue"] = df["transaction_qty"] * df["unit_price"]

# ---------------------------
# SIDEBAR FILTERS
# ---------------------------
st.sidebar.header("🔎 Filters")

category_filter = st.sidebar.multiselect(
    "Select Product Category",
    df["product_category"].unique(),
    default=df["product_category"].unique()
)

store_filter = st.sidebar.multiselect(
    "Select Store Location",
    df["store_location"].unique(),
    default=df["store_location"].unique()
)

top_n = st.sidebar.slider("Select Top N Products", 5, 20, 10)

filtered_df = df[
    (df["product_category"].isin(category_filter)) &
    (df["store_location"].isin(store_filter))
]

# ---------------------------
# KPI SECTION
# ---------------------------
total_revenue = filtered_df["revenue"].sum()
total_transactions = filtered_df["transaction_id"].count()
total_products = filtered_df["product_detail"].nunique()

col1, col2, col3 = st.columns(3)

col1.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
col2.metric("🧾 Total Transactions", total_transactions)
col3.metric("📦 Unique Products", total_products)

st.divider()

# ---------------------------
# CATEGORY REVENUE
# ---------------------------
st.subheader("📊 Revenue by Category")

category_revenue = (
    filtered_df.groupby("product_category")["revenue"]
    .sum()
    .sort_values()
)

fig1, ax1 = plt.subplots()
category_revenue.plot(kind="barh", ax=ax1)
ax1.set_xlabel("Revenue")
ax1.set_ylabel("Category")
st.pyplot(fig1)

# ---------------------------
# TOP PRODUCTS
# ---------------------------
st.subheader(f"🏆 Top {top_n} Revenue Generating Products")

product_revenue = (
    filtered_df.groupby("product_detail")["revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(top_n)
)

fig2, ax2 = plt.subplots()
product_revenue.sort_values().plot(kind="barh", ax=ax2)
ax2.set_xlabel("Revenue")
ax2.set_ylabel("Product")
st.pyplot(fig2)

# ---------------------------
# PARETO ANALYSIS
# ---------------------------
st.subheader("📈 Pareto (80/20) Analysis")

pareto_df = (
    filtered_df.groupby("product_detail")["revenue"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

pareto_df["cumulative_%"] = (
    pareto_df["revenue"].cumsum() /
    pareto_df["revenue"].sum()
) * 100

fig3, ax3 = plt.subplots()
ax3.plot(pareto_df["cumulative_%"].values)
ax3.axhline(80, linestyle="--")
ax3.set_ylabel("Cumulative Revenue %")
ax3.set_xlabel("Products (Ranked)")
st.pyplot(fig3)

# ---------------------------
# VOLUME VS REVENUE
# ---------------------------
st.subheader("🔍 Volume vs Revenue Analysis")

volume = filtered_df.groupby("product_detail")["transaction_qty"].sum().reset_index()
revenue = filtered_df.groupby("product_detail")["revenue"].sum().reset_index()

merged = pd.merge(volume, revenue, on="product_detail")

fig4, ax4 = plt.subplots()
ax4.scatter(merged["transaction_qty"], merged["revenue"])
ax4.set_xlabel("Total Units Sold")
ax4.set_ylabel("Revenue")
st.pyplot(fig4)

st.success("Dashboard Loaded Successfully ✅")
