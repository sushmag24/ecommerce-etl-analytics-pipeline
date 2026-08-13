"""
E-Commerce Sales Analytics Dashboard
=====================================
Interactive Streamlit dashboard analyzing 113,000 e-commerce sales transactions.
Ingests cleaned data from SQLite (data/ecommerce.db or output/ecommerce.db) / Excel.
"""

import sqlite3
import os
import pandas as pd
import plotly.express as px
import streamlit as st

# ── Page Configuration ────────────────────────────────────────────────────────
st.set_page_config(
    page_title="E-Commerce Sales Analytics Dashboard",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS for Clean, Professional UI ──────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8fafc; }
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
    
    /* Header styling */
    .main-title { font-size: 2rem; font-weight: 700; color: #0f172a; margin-bottom: 0.2rem; }
    .main-subtitle { font-size: 0.95rem; color: #475569; margin-bottom: 1.2rem; }
    
    /* Metric card styling */
    .metric-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        border-left: 4px solid #2563eb;
        margin-bottom: 0.8rem;
    }
    .metric-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.2;
    }
    .metric-sub {
        font-size: 0.78rem;
        color: #64748b;
        margin-top: 4px;
    }
    
    /* Section headers & dividers */
    .section-divider {
        border: none;
        border-top: 1px solid #e2e8f0;
        margin: 1.5rem 0;
    }
    h3 {
        color: #1e293b !important;
        font-size: 1.15rem !important;
        font-weight: 600 !important;
        margin-bottom: 0.8rem !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Data Loading ──────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading e-commerce transaction data...")
def load_data():
    """Load cleaned transaction records from SQLite database or fallback Excel."""
    base = os.path.dirname(os.path.abspath(__file__))
    db_data = os.path.join(base, "data", "ecommerce.db")
    db_out  = os.path.join(base, "output", "ecommerce.db")
    xlsx    = os.path.join(base, "output", "cleaned_sales_data.xlsx")

    if os.path.exists(db_data):
        con = sqlite3.connect(db_data)
        df = pd.read_sql_query("SELECT * FROM Table1", con)
        con.close()
    elif os.path.exists(db_out):
        con = sqlite3.connect(db_out)
        df = pd.read_sql_query("SELECT * FROM Table1", con)
        con.close()
    elif os.path.exists(xlsx):
        df = pd.read_excel(xlsx)
    else:
        st.error("No dataset found. Please execute the ETL pipeline (`python pipeline.py`) first.")
        st.stop()

    df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
    df["Year"]      = df["OrderDate"].dt.year
    df["Month"]     = df["OrderDate"].dt.to_period("M").astype(str)
    return df


df = load_data()

# ── Sidebar Filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shopping-cart.png", width=50)
    st.title("Filters")
    st.markdown("Filter analytics by transaction parameters:")

    # Year filter
    years = sorted([int(y) for y in df["Year"].dropna().unique().tolist()])
    sel_years = st.multiselect("Year", years, default=years)

    # Product Category filter
    categories = sorted(df["Product Category"].dropna().unique().tolist())
    sel_cats = st.multiselect("Product Category", categories, default=categories)

    # Region / Zone filter
    zones = sorted(df["Zone"].dropna().unique().tolist())
    sel_zones = st.multiselect("Region / Zone", zones, default=zones)

    # Customer Gender filter
    genders = sorted(df["Customer Gender"].dropna().unique().tolist())
    sel_genders = st.multiselect("Customer Gender", genders, default=genders)

    st.markdown("---")
    st.caption("📊 **Dataset Summary**")
    st.caption(f"Total Transactions: **{len(df):,}**")
    st.caption("Source: Cleaned SQLite Database")

# Apply Sidebar Filters
fdf = df[
    df["Year"].isin(sel_years) &
    df["Product Category"].isin(sel_cats) &
    df["Zone"].isin(sel_zones) &
    df["Customer Gender"].isin(sel_genders)
]

# ── Header Section ────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🛒 E-Commerce Sales Analytics Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="main-subtitle">Analyzing <strong>{len(fdf):,}</strong> of {len(df):,} e-commerce transactions '
    f'processed through the Python ETL pipeline (SQL Server / SQLite & Power BI integration).</div>',
    unsafe_allow_html=True
)
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# Guard against empty filter selection
if fdf.empty:
    st.warning("⚠️ No data matches the selected filters. Please adjust your sidebar selections.")
    st.stop()

# ── KPI Cards Section ─────────────────────────────────────────────────────────
total_sales     = fdf["Sale Price"].sum()
total_orders    = len(fdf)
total_customers = fdf["CustomerID"].nunique()
aov             = fdf["Sale Price"].mean() if total_orders > 0 else 0.0
total_units     = fdf["Order Quantity"].sum()
return_rate     = (fdf["Status"] == "Returned").mean() * 100 if total_orders > 0 else 0.0
avg_rating      = fdf["Rating"].mean() if total_orders > 0 else 0.0
total_shipping  = fdf["Shipping Fee"].sum()

k1, k2, k3, k4 = st.columns(4)
k5, k6, k7, k8 = st.columns(4)

def render_kpi(col, label, value, sub="", color="#2563eb"):
    col.markdown(f"""
    <div class="metric-card" style="border-left-color:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

render_kpi(k1, "Total Revenue",        f"GH₵ {total_sales:,.0f}",    "Gross revenue",           "#2563eb")
render_kpi(k2, "Total Orders",         f"{total_orders:,}",            "Processed orders",        "#7c3aed")
render_kpi(k3, "Unique Customers",     f"{total_customers:,}",         "Distinct customer IDs",   "#059669")
render_kpi(k4, "Avg. Order Value",     f"GH₵ {aov:,.2f}",             "Average spend / order",   "#d97706")
render_kpi(k5, "Units Sold",           f"{total_units:,.0f}",          "Items purchased",         "#0891b2")
render_kpi(k6, "Return Rate",          f"{return_rate:.1f}%",          "Orders returned",         "#dc2626")
render_kpi(k7, "Avg. Customer Rating", f"{avg_rating:.2f} / 5",        "Satisfaction score",      "#7c3aed")
render_kpi(k8, "Shipping Revenue",     f"GH₵ {total_shipping:,.0f}",  "Total shipping charges",  "#059669")

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 1: Monthly Trend & Revenue by Category ────────────────────────────────
c_trend, c_cat = st.columns([3, 2])

with c_trend:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = (
        fdf.groupby("Month")["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Monthly Sales"})
        .sort_values("Month")
    )
    fig_trend = px.area(
        monthly, x="Month", y="Monthly Sales",
        color_discrete_sequence=["#2563eb"],
        template="plotly_white",
    )
    fig_trend.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="", yaxis_title="Revenue (GH₵)",
        hovermode="x unified",
        xaxis=dict(tickangle=-45),
        height=320,
    )
    fig_trend.update_traces(
        fill="tozeroy",
        line=dict(width=2),
        hovertemplate="GH₵ %{y:,.0f}",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with c_cat:
    st.subheader("🗂️ Revenue by Category")
    cat_rev = (
        fdf.groupby("Product Category")["Sale Price"]
        .sum()
        .reset_index()
        .sort_values("Sale Price", ascending=True)
    )
    fig_cat = px.bar(
        cat_rev, x="Sale Price", y="Product Category",
        orientation="h",
        color="Sale Price",
        color_continuous_scale="Blues",
        template="plotly_white",
    )
    fig_cat.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        coloraxis_showscale=False,
        height=320,
    )
    fig_cat.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_cat, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 2: Regional Performance & Order Status ────────────────────────────────
c_reg, c_status = st.columns(2)

with c_reg:
    st.subheader("🗺️ Sales by Region & Location")
    region = (
        fdf.groupby(["Zone", "Location"])["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Sales"})
        .sort_values("Sales", ascending=False)
    )
    fig_region = px.bar(
        region, x="Sales", y="Location", color="Zone",
        orientation="h", template="plotly_white",
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_region.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        legend_title="Zone",
        height=320,
    )
    fig_region.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_region, use_container_width=True)

with c_status:
    st.subheader("📦 Delivery & Return Status")
    status_counts = fdf["Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    colors = {"Delivered": "#059669", "Returned": "#dc2626", "Pending": "#d97706"}
    fig_status = px.pie(
        status_counts, names="Status", values="Count",
        color="Status",
        color_discrete_map=colors,
        hole=0.45,
        template="plotly_white",
    )
    fig_status.update_layout(
        margin=dict(l=10, r=10, t=10, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        height=320,
    )
    fig_status.update_traces(
        textposition="outside",
        textinfo="percent+label",
        hovertemplate="%{label}: %{value:,} orders",
    )
    st.plotly_chart(fig_status, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 3: Top Products & Gender Demographics ────────────────────────────────
c_prod, c_gender = st.columns([3, 2])

with c_prod:
    st.subheader("🏆 Top 10 Products by Revenue")
    top_products = (
        fdf.groupby("Product")["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Total Revenue"})
        .nlargest(10, "Total Revenue")
        .sort_values("Total Revenue")
    )
    top_products["Short Name"] = top_products["Product"].str[:42] + "…"
    fig_prod = px.bar(
        top_products, x="Total Revenue", y="Short Name",
        orientation="h",
        color="Total Revenue",
        color_continuous_scale="Purples",
        template="plotly_white",
    )
    fig_prod.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        coloraxis_showscale=False,
        height=320,
    )
    fig_prod.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_prod, use_container_width=True)

with c_gender:
    st.subheader("👥 Sales by Gender")
    gender = (
        fdf.groupby("Customer Gender")["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Sales"})
    )
    fig_gender = px.pie(
        gender, names="Customer Gender", values="Sales",
        color_discrete_sequence=["#2563eb", "#7c3aed"],
        hole=0.45, template="plotly_white",
    )
    fig_gender.update_layout(
        margin=dict(l=10, r=10, t=10, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
        height=320,
    )
    fig_gender.update_traces(
        textposition="outside",
        textinfo="percent+label",
        hovertemplate="%{label}: GH₵ %{value:,.0f}",
    )
    st.plotly_chart(fig_gender, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 4: Age Cohorts & Return Reasons ───────────────────────────────────────
c_age, c_reason = st.columns(2)

with c_age:
    st.subheader("🎂 Revenue by Customer Age Group")
    bins   = [0, 25, 35, 50, 100]
    labels = ["18–25 (Gen Z)", "26–35 (Millennial)", "36–50 (Gen X)", "51+ (Boomer)"]
    fdf_age = fdf.copy()
    fdf_age["Age Group"] = pd.cut(fdf_age["Customer Age"], bins=bins, labels=labels)
    age_rev = (
        fdf_age.groupby("Age Group", observed=True)["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Revenue"})
    )
    fig_age = px.bar(
        age_rev, x="Age Group", y="Revenue",
        color="Age Group",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        template="plotly_white",
    )
    fig_age.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="", yaxis_title="Revenue (GH₵)",
        showlegend=False,
        height=320,
    )
    fig_age.update_traces(hovertemplate="%{x}: GH₵ %{y:,.0f}")
    st.plotly_chart(fig_age, use_container_width=True)

with c_reason:
    st.subheader("↩️ Top Return Reasons")
    returned = fdf[fdf["Status"] == "Returned"]
    if not returned.empty and "Reason" in returned.columns:
        reasons = returned["Reason"].value_counts().reset_index()
        reasons.columns = ["Reason", "Count"]
        reasons = reasons[reasons["Reason"] != ""].head(6)
        fig_ret = px.bar(
            reasons, x="Count", y="Reason",
            orientation="h",
            color="Count",
            color_continuous_scale="Reds",
            template="plotly_white",
        )
        fig_ret.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="Returned Orders", yaxis_title="",
            coloraxis_showscale=False,
            height=320,
        )
        fig_ret.update_traces(hovertemplate="%{y}: %{x:,} orders")
        st.plotly_chart(fig_ret, use_container_width=True)
    else:
        st.info("No return data for current selection.")

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Data Table Sample ─────────────────────────────────────────────────────────
with st.expander("📋 View Cleaned Transaction Data Sample (first 500 records)"):
    st.dataframe(fdf.head(500), use_container_width=True, height=350)

# ── Dashboard Footer ──────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; color:#94a3b8; font-size:0.8rem; padding-top:1rem;">
    E-Commerce Sales Analytics &nbsp;·&nbsp;
    Python · Pandas · SQLite · Streamlit · Plotly &nbsp;·&nbsp;
    Processing 113,000 Cleaned Transaction Records
</div>
""", unsafe_allow_html=True)
