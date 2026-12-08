"""Executive Retail BI Dashboard — Customer Shopping Dataset (Istanbul malls, 2021-2023).

Run locally:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Retail BI Dashboard", page_icon="🛍️", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "customer_shopping_data.csv"
TEMPLATE = "plotly_dark"
AGE_BINS = [17, 24, 34, 44, 54, 64, 100]
AGE_LABELS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]


# ----------------------------------------------------------------------------
# 1. Data layer (cached)
# ----------------------------------------------------------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.strip().lower() for c in df.columns]
    df["invoice_date"] = pd.to_datetime(df["invoice_date"], dayfirst=True, errors="coerce")
    required = ["invoice_no", "customer_id", "gender", "age", "category",
                "quantity", "price", "payment_method", "invoice_date", "shopping_mall"]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")
    df = df.dropna(subset=["invoice_date", "price", "quantity", "invoice_no"]).copy()
    # In this source dataset, price is already the transaction-line total.
    # Multiplying it by quantity would double-count units and inflate revenue.
    df["revenue"] = df["price"]
    df["year_month"] = df["invoice_date"].dt.to_period("M").dt.to_timestamp()
    df["age_group"] = pd.cut(df["age"], bins=AGE_BINS, labels=AGE_LABELS)
    return df


def fmt_money(x: float) -> str:
    if abs(x) >= 1e9:
        return f"TRY {x / 1e9:.2f}B"
    if abs(x) >= 1e6:
        return f"TRY {x / 1e6:.2f}M"
    if abs(x) >= 1e3:
        return f"TRY {x / 1e3:.1f}K"
    return f"TRY {x:,.0f}"


def kpis(d: pd.DataFrame) -> dict:
    orders = d["invoice_no"].nunique()
    rev = d["revenue"].sum()
    return {
        "revenue": rev,
        "orders": orders,
        "aov": rev / orders if orders else 0,
        "units": d["quantity"].sum(),
        "customers": d["customer_id"].nunique(),
    }


def delta_pct(cur: float, prev: float):
    return None if not prev else f"{(cur - prev) / prev * 100:+.1f}%"


# ----------------------------------------------------------------------------
# 2. Load + guard
# ----------------------------------------------------------------------------
if not DATA_PATH.exists():
    st.error(
        "Dataset not found. Download `customer_shopping_data.csv` from Kaggle "
        "(mehmettahiraslan/customer-shopping-dataset) and put it in the `data/` folder."
    )
    st.stop()

df = load_data()

# ----------------------------------------------------------------------------
# 3. Sidebar filters (OLAP slice / dice)
# ----------------------------------------------------------------------------
st.sidebar.title("🎛️ Filters")
min_d, max_d = df["invoice_date"].min().date(), df["invoice_date"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
malls = st.sidebar.multiselect("Shopping mall", sorted(df["shopping_mall"].unique()),
                               default=sorted(df["shopping_mall"].unique()))
cats = st.sidebar.multiselect("Category", sorted(df["category"].unique()),
                              default=sorted(df["category"].unique()))
pays = st.sidebar.multiselect("Payment method", sorted(df["payment_method"].unique()),
                              default=sorted(df["payment_method"].unique()))
genders = st.sidebar.multiselect("Gender", sorted(df["gender"].unique()),
                                 default=sorted(df["gender"].unique()))

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.warning("Please select both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

mask = (
    df["invoice_date"].between(start, end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))
    & df["shopping_mall"].isin(malls)
    & df["category"].isin(cats)
    & df["payment_method"].isin(pays)
    & df["gender"].isin(genders)
)
filtered = df[mask]

st.title("🛍️ Executive Retail BI Dashboard")
st.caption("Istanbul shopping malls • Customer Shopping Dataset • 2021–2023")

if filtered.empty:
    st.warning("No data matches the current filters. Select at least one value in each filter or widen the date range.")
    st.stop()

# ----------------------------------------------------------------------------
# 4. KPI cards with deltas (vs. previous period of equal length, same other filters)
# ----------------------------------------------------------------------------
span = end - start + pd.Timedelta(days=1)
prev_mask = (
    df["invoice_date"].between(start - span, start - pd.Timedelta(seconds=1))
    & df["shopping_mall"].isin(malls)
    & df["category"].isin(cats)
    & df["payment_method"].isin(pays)
    & df["gender"].isin(genders)
)
cur, prev = kpis(filtered), kpis(df[prev_mask])
has_prev = prev["orders"] > 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", fmt_money(cur["revenue"]), delta_pct(cur["revenue"], prev["revenue"]) if has_prev else None)
c2.metric("Orders", f"{cur['orders']:,}", delta_pct(cur["orders"], prev["orders"]) if has_prev else None)
c3.metric("Avg Order Value", fmt_money(cur["aov"]), delta_pct(cur["aov"], prev["aov"]) if has_prev else None)
c4.metric("Units Sold", f"{cur['units']:,}", delta_pct(cur["units"], prev["units"]) if has_prev else None)
c5.metric("Unique Customers", f"{cur['customers']:,}", delta_pct(cur["customers"], prev["customers"]) if has_prev else None)
st.caption("Deltas compare against the previous period of equal length (same filters)."
           if has_prev else "No previous period available for comparison in the selected range.")

# ----------------------------------------------------------------------------
# 5. Automated insight engine
# ----------------------------------------------------------------------------
cat_rev = filtered.groupby("category")["revenue"].sum().sort_values(ascending=False)
mall_rev = filtered.groupby("shopping_mall")["revenue"].sum().sort_values(ascending=False)
monthly = (filtered.groupby("year_month")
           .agg(revenue=("revenue", "sum"), orders=("invoice_no", "nunique")).reset_index())

st.subheader("💡 Automated Insights")
st.success(f"🏆 **{mall_rev.index[0]}** leads with {fmt_money(mall_rev.iloc[0])} "
           f"({mall_rev.iloc[0] / mall_rev.sum():.1%} of revenue). "
           f"Top category: **{cat_rev.index[0]}** ({cat_rev.iloc[0] / cat_rev.sum():.1%}).")
if len(mall_rev) > 1:
    st.warning(f"⚠️ Action needed: **{mall_rev.index[-1]}** is the weakest mall at "
               f"{fmt_money(mall_rev.iloc[-1])} — review footfall, promotions and tenant mix.")
if len(monthly) >= 2:
    worst = monthly.loc[monthly["revenue"].idxmin()]
    st.info(f"📉 Lowest revenue month: **{worst['year_month']:%b %Y}** ({fmt_money(worst['revenue'])}).")

# ----------------------------------------------------------------------------
# 6. Tabs with interactive Plotly visuals
# ----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(["📈 Trend", "📊 Comparison", "🎯 Relationship & Drill-down", "🏆 Scorecard & Data"])

with tab1:
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(go.Bar(x=monthly["year_month"], y=monthly["revenue"], name="Revenue (TRY)",
                         marker_color="#3B82F6"), secondary_y=False)
    fig.add_trace(go.Scatter(x=monthly["year_month"], y=monthly["orders"], name="Orders",
                             mode="lines+markers", line=dict(color="#10B981", width=3)), secondary_y=True)
    fig.update_layout(template=TEMPLATE, hovermode="x unified", title="Monthly Revenue vs. Orders")
    fig.update_yaxes(title_text="Revenue (TRY)", secondary_y=False)
    fig.update_yaxes(title_text="Orders", secondary_y=True)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    a, b = st.columns(2)
    cat = (filtered.groupby("category", as_index=False)
           .agg(revenue=("revenue", "sum"), orders=("invoice_no", "nunique")))
    cat["aov"] = cat["revenue"] / cat["orders"]
    cat = cat.sort_values("revenue")
    fig = px.bar(cat, x="revenue", y="category", orientation="h", color="aov",
                 color_continuous_scale="Tealgrn", text_auto=".3s", template=TEMPLATE,
                 title="Revenue by Category (color = Avg Order Value)")
    a.plotly_chart(fig, use_container_width=True)

    pay = filtered.groupby("payment_method", as_index=False)["revenue"].sum()
    fig = px.pie(pay, names="payment_method", values="revenue", hole=0.5, template=TEMPLATE,
                 title="Payment Method Mix")
    b.plotly_chart(fig, use_container_width=True)

    heat = filtered.pivot_table(values="revenue", index="shopping_mall", columns="category", aggfunc="sum")
    fig = px.imshow(heat, aspect="auto", color_continuous_scale="Tealgrn", template=TEMPLATE,
                    title="Mall × Category Revenue Cube (heatmap)")
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    fig = px.sunburst(filtered, path=["shopping_mall", "category", "payment_method"], values="revenue",
                      template=TEMPLATE, title="Drill-down: Mall → Category → Payment (click to drill)")
    st.plotly_chart(fig, use_container_width=True)

    seg = (filtered.groupby(["age_group", "category"], observed=True)
           .agg(orders=("invoice_no", "nunique"), revenue=("revenue", "sum"),
                avg_line_value=("revenue", "mean")).reset_index())
    try:
        fig = px.scatter(seg, x="orders", y="revenue", size="avg_line_value", color="category",
                         hover_name="age_group", trendline="ols", template=TEMPLATE,
                         title="Orders vs. Revenue by Age Group × Category (bubble = average line value)")
    except Exception:  # statsmodels missing or too few points per group
        fig = px.scatter(seg, x="orders", y="revenue", size="avg_line_value", color="category",
                         hover_name="age_group", template=TEMPLATE,
                         title="Orders vs. Revenue by Age Group × Category (bubble = average line value)")
    st.plotly_chart(fig, use_container_width=True)

    fig = px.box(filtered, x="category", y="price", color="category", template=TEMPLATE,
                 title="Transaction Line Value by Category", log_y=True)
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    monthly_mall = (filtered.groupby(["shopping_mall", "year_month"])["revenue"].sum()
                    .unstack(fill_value=0))
    score = (filtered.groupby("shopping_mall")
             .agg(Revenue=("revenue", "sum"), Orders=("invoice_no", "nunique"), Avg_Age=("age", "mean"))
             .reset_index())
    score["AOV"] = score["Revenue"] / score["Orders"]
    score["Trend"] = score["shopping_mall"].map(lambda m: monthly_mall.loc[m].tolist()[-12:])
    score["Revenue_M"] = score["Revenue"] / 1e6
    score = score.sort_values("Revenue", ascending=False)
    st.dataframe(
        score[["shopping_mall", "Revenue_M", "Orders", "AOV", "Avg_Age", "Trend"]],
        use_container_width=True, hide_index=True,
        column_config={
            "shopping_mall": "Mall",
            "Revenue_M": st.column_config.ProgressColumn(
                "Revenue (TRY M)", format="%.1f", min_value=0, max_value=float(score["Revenue_M"].max())),
            "Orders": st.column_config.NumberColumn("Orders", format="%d"),
            "AOV": st.column_config.NumberColumn("Avg Order (TRY)", format="%.0f"),
            "Avg_Age": st.column_config.NumberColumn("Avg Age", format="%.1f"),
            "Trend": st.column_config.LineChartColumn("Monthly Trend"),
        },
    )
    st.download_button("⬇️ Download filtered data (CSV)",
                       filtered.drop(columns=["year_month", "age_group"]).to_csv(index=False).encode("utf-8"),
                       file_name="filtered_shopping_data.csv", mime="text/csv")
    with st.expander("Preview raw rows (HOLAP drill-down)"):
        st.dataframe(filtered.head(500), use_container_width=True, hide_index=True)
