"""
E-Commerce Sales Analytics Dashboard
=====================================
Interactive Streamlit dashboard powered by the ETL pipeline output.
Reads from output/ecommerce.db (SQLite) or falls back to cleaned CSV.

Deploy free at: https://streamlit.io/cloud
"""

import sqlite3
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="E-Commerce Sales Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        border-left: 4px solid #2563eb;
    }
    .metric-label { font-size: 0.78rem; color: #6b7280; font-weight: 600;
                    text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 4px; }
    .metric-value { font-size: 1.8rem; font-weight: 700; color: #111827; }
    .metric-sub   { font-size: 0.8rem; color: #6b7280; margin-top: 2px; }
    h1 { color: #111827 !important; }
    h2, h3 { color: #1f2937 !important; }
    .section-divider { border: none; border-top: 1px solid #e5e7eb; margin: 1.5rem 0; }
</style>
""", unsafe_allow_html=True)


# ── Data loading ──────────────────────────────────────────────────────────────
@st.cache_data(show_spinner="Loading data...")
def load_data():
    """Load cleaned data: data/ecommerce.db → output/ecommerce.db → output Excel."""
    base = os.path.dirname(os.path.abspath(__file__))

    # Priority 1: data/ folder (committed to GitHub for Streamlit Cloud)
    db_data = os.path.join(base, "data", "ecommerce.db")
    # Priority 2: local pipeline output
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
        st.error("No data source found. Run `python pipeline.py` first.")
        st.stop()

    # Parse dates
    df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
    df["Year"]      = df["OrderDate"].dt.year
    df["Month"]     = df["OrderDate"].dt.to_period("M").astype(str)
    return df


df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/shopping-cart.png", width=60)
    st.title("🛒 Analytics Filters")
    st.markdown("---")

    years = sorted(df["Year"].dropna().unique().tolist())
    sel_years = st.multiselect("Year", years, default=years)

    categories = sorted(df["Product Category"].dropna().unique().tolist())
    sel_cats = st.multiselect("Product Category", categories, default=categories)

    zones = sorted(df["Zone"].dropna().unique().tolist())
    sel_zones = st.multiselect("Zone", zones, default=zones)

    st.markdown("---")
    st.caption("Data: ETL Pipeline Output")
    st.caption(f"Total records: {len(df):,}")

# Apply filters
fdf = df[
    df["Year"].isin(sel_years) &
    df["Product Category"].isin(sel_cats) &
    df["Zone"].isin(sel_zones)
]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🛒 E-Commerce Sales Analytics Dashboard")
st.markdown("End-to-end ETL pipeline output — Python · SQL · Power BI · SQLite")
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── KPI Cards ─────────────────────────────────────────────────────────────────
total_sales    = fdf["Sale Price"].sum()
total_orders   = len(fdf)
total_customers = fdf["CustomerID"].nunique()
aov            = fdf["Sale Price"].mean()
total_units    = fdf["Order Quantity"].sum()
return_rate    = (fdf["Status"] == "Returned").mean() * 100
avg_rating     = fdf["Rating"].mean()
total_shipping = fdf["Shipping Fee"].sum()

k1, k2, k3, k4 = st.columns(4)
k5, k6, k7, k8 = st.columns(4)

def kpi(col, label, value, sub="", color="#2563eb"):
    col.markdown(f"""
    <div class="metric-card" style="border-left-color:{color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

kpi(k1, "Total Revenue",       f"GH₵ {total_sales:,.0f}",   "Gross sales revenue",      "#2563eb")
kpi(k2, "Total Orders",        f"{total_orders:,}",           "Order transactions",       "#7c3aed")
kpi(k3, "Unique Customers",    f"{total_customers:,}",        "Distinct customer IDs",    "#059669")
kpi(k4, "Avg. Order Value",    f"GH₵ {aov:,.2f}",            "Revenue per order",        "#d97706")
kpi(k5, "Units Sold",          f"{total_units:,}",            "Total items purchased",    "#0891b2")
kpi(k6, "Return Rate",         f"{return_rate:.1f}%",         "Orders returned",          "#dc2626")
kpi(k7, "Avg. Customer Rating",f"{avg_rating:.2f} / 5",       "Satisfaction score",       "#7c3aed")
kpi(k8, "Shipping Revenue",    f"GH₵ {total_shipping:,.0f}", "Total shipping fees",      "#059669")

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 1: Monthly Trend + Category Breakdown ─────────────────────────────────
col_left, col_right = st.columns([3, 2])

with col_left:
    st.subheader("📈 Monthly Sales Trend")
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
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="", yaxis_title="Revenue (GH₵)",
        hovermode="x unified",
        xaxis=dict(tickangle=-45),
    )
    fig_trend.update_traces(
        fill="tozeroy",
        line=dict(width=2),
        hovertemplate="GH₵ %{y:,.0f}",
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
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
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        coloraxis_showscale=False,
    )
    fig_cat.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_cat, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 2: Regional Sales + Delivery Status ───────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("🗺️ Sales by Region")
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
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        legend_title="Zone",
    )
    fig_region.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_region, use_container_width=True)

with col_b:
    st.subheader("📦 Delivery & Return Status")
    status_counts = fdf["Status"].value_counts().reset_index()
    status_counts.columns = ["Status", "Count"]
    colors = {"Delivered": "#059669", "Returned": "#dc2626"}
    fig_status = px.pie(
        status_counts, names="Status", values="Count",
        color="Status",
        color_discrete_map=colors,
        hole=0.45,
        template="plotly_white",
    )
    fig_status.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2),
    )
    fig_status.update_traces(
        textposition="outside",
        textinfo="percent+label",
        hovertemplate="%{label}: %{value:,} orders",
    )
    st.plotly_chart(fig_status, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 3: Top Products + Customer Demographics ───────────────────────────────
col_c, col_d = st.columns([3, 2])

with col_c:
    st.subheader("🏆 Top 10 Products by Revenue")
    top_products = (
        fdf.groupby("Product")["Sale Price"]
        .sum()
        .reset_index()
        .rename(columns={"Sale Price": "Total Revenue"})
        .nlargest(10, "Total Revenue")
        .sort_values("Total Revenue")
    )
    # Truncate long names
    top_products["Short Name"] = top_products["Product"].str[:45] + "…"
    fig_prod = px.bar(
        top_products, x="Total Revenue", y="Short Name",
        orientation="h",
        color="Total Revenue",
        color_continuous_scale="Purples",
        template="plotly_white",
    )
    fig_prod.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="Revenue (GH₵)", yaxis_title="",
        coloraxis_showscale=False,
    )
    fig_prod.update_traces(hovertemplate="GH₵ %{x:,.0f}")
    st.plotly_chart(fig_prod, use_container_width=True)

with col_d:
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
        margin=dict(l=0, r=0, t=10, b=60),
        legend=dict(orientation="h", yanchor="bottom", y=-0.3),
    )
    fig_gender.update_traces(
        textposition="outside",
        textinfo="percent+label",
        hovertemplate="%{label}: GH₵ %{value:,.0f}",
    )
    st.plotly_chart(fig_gender, use_container_width=True)

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Row 4: Age Group + Return Reasons ────────────────────────────────────────
col_e, col_f = st.columns(2)

with col_e:
    st.subheader("🎂 Revenue by Age Group")
    bins   = [0, 25, 35, 50, 100]
    labels = ["18–25 (Gen Z)", "26–35 (Millennial)", "36–50 (Gen X)", "51+ (Boomer)"]
    fdf2 = fdf.copy()
    fdf2["Age Group"] = pd.cut(fdf2["Customer Age"], bins=bins, labels=labels)
    age_rev = (
        fdf2.groupby("Age Group", observed=True)["Sale Price"]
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
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="", yaxis_title="Revenue (GH₵)",
        showlegend=False,
    )
    fig_age.update_traces(hovertemplate="%{x}: GH₵ %{y:,.0f}")
    st.plotly_chart(fig_age, use_container_width=True)

with col_f:
    st.subheader("↩️ Top Return Reasons")
    returned = fdf[fdf["Status"] == "Returned"]
    if not returned.empty and "Reason" in returned.columns:
        reasons = (
            returned["Reason"].value_counts()
            .reset_index()
            .rename(columns={"index": "Reason", "count": "Count"})
            .head(6)
        )
        fig_ret = px.bar(
            reasons, x="count", y="Reason",
            orientation="h",
            color="count",
            color_continuous_scale="Reds",
            template="plotly_white",
        )
        fig_ret.update_layout(
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis_title="Returned Orders", yaxis_title="",
            coloraxis_showscale=False,
        )
        fig_ret.update_traces(hovertemplate="%{y}: %{x:,} orders")
        st.plotly_chart(fig_ret, use_container_width=True)
    else:
        st.info("No returned orders in selected filters.")

st.markdown('<hr class="section-divider">', unsafe_allow_html=True)

# ── Data Table ────────────────────────────────────────────────────────────────
with st.expander("📋 View Cleaned Data Sample (first 500 rows)"):
    st.dataframe(fdf.head(500), use_container_width=True, height=350)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center; color:#9ca3af; font-size:0.8rem; padding-top:1rem;">
    E-Commerce Sales Analytics Pipeline &nbsp;·&nbsp;
    Built with Python, Pandas, SQL, SQLite, Streamlit & Plotly &nbsp;·&nbsp;
    ETL pipeline processes 113,000 cleaned records
</div>
""", unsafe_allow_html=True)
