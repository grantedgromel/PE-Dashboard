"""
PE Deal Tracker — Lower Middle Market ($10M–$500M EV)
Streamlit Dashboard with live BusinessWire RSS feed
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, datetime
from sqlalchemy import func

from config import SECTOR_COLORS, US_STATES
from database import init_db, get_session, Deal, RawPressRelease
from services.rss_fetcher import fetch_feeds
from services.deal_extractor import process_press_releases

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="PE Deal Tracker — LMM",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# Custom CSS for polished look
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Remove default padding bloat */
    .block-container { padding-top: 1.5rem; padding-bottom: 0; max-width: 1400px; }

    /* Header bar */
    .main-header {
        background: linear-gradient(135deg, #0f2035 0%, #1e3a5f 100%);
        color: white;
        padding: 1.2rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .main-header h1 {
        margin: 0; font-size: 1.5rem; font-weight: 700; letter-spacing: -0.02em;
    }
    .main-header .badge {
        background: rgba(255,255,255,0.15);
        padding: 0.25rem 0.75rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 500;
        letter-spacing: 0.03em;
    }

    /* KPI Metric Cards */
    .kpi-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        transition: box-shadow 0.2s;
    }
    .kpi-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.08); }
    .kpi-label {
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin-bottom: 0.4rem;
    }
    .kpi-value {
        font-size: 1.75rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .kpi-sub { font-size: 0.7rem; color: #94a3b8; margin-top: 0.3rem; }

    /* Chart containers */
    .chart-box {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 1.25rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .chart-title {
        font-size: 0.85rem;
        font-weight: 600;
        color: #334155;
        margin-bottom: 0.75rem;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid #f1f5f9;
    }

    /* Sidebar polish */
    [data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e2e8f0;
    }
    [data-testid="stSidebar"] .block-container { padding-top: 1rem; }

    /* Clean up dataframe */
    .stDataFrame { border-radius: 8px; overflow: hidden; }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] { gap: 2px; }
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 1.25rem;
        font-weight: 500;
        font-size: 0.85rem;
    }

    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] { background: transparent; }

    /* Deal detail expander */
    .deal-detail { padding: 0.5rem 0; }
    .deal-detail dt { font-size: 0.7rem; color: #64748b; font-weight: 600; text-transform: uppercase; }
    .deal-detail dd { font-size: 0.9rem; color: #0f172a; margin-bottom: 0.6rem; margin-left: 0; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Database init
# ─────────────────────────────────────────────
@st.cache_resource
def setup_db():
    init_db()
    return True

setup_db()


# ─────────────────────────────────────────────
# Data loading
# ─────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_deals() -> pd.DataFrame:
    db = get_session()
    try:
        deals = db.query(Deal).order_by(Deal.deal_date.desc()).all()
        if not deals:
            return pd.DataFrame()
        records = []
        for d in deals:
            records.append({
                "id": d.id,
                "Date": d.deal_date,
                "Target": d.target or "—",
                "Buyer": d.buyer or "—",
                "Seller": d.seller or "—",
                "Deal Value ($M)": d.deal_value,
                "EV/EBITDA": d.ev_ebitda,
                "EV/Revenue": d.ev_revenue,
                "Sector": d.sector,
                "Geography": d.geography,
                "Headline": d.headline or "",
                "Source URL": d.source_url or "",
                "Confidence": d.confidence_score,
            })
        return pd.DataFrame(records)
    finally:
        db.close()


# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <div>
        <h1>PE Deal Tracker</h1>
    </div>
    <div class="badge">LMM &nbsp;·&nbsp; $10M – $500M EV &nbsp;·&nbsp; BusinessWire Feed</div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Sidebar filters
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("### Filters")

    # Pipeline controls
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Refresh Feed", use_container_width=True):
            with st.spinner("Fetching..."):
                db = get_session()
                try:
                    new_prs = fetch_feeds(db)
                    new_deals = process_press_releases(db)
                    st.cache_data.clear()
                    st.success(f"+{new_prs} articles, +{new_deals} deals")
                finally:
                    db.close()
    with col2:
        if st.button("🗑 Clear Filters", use_container_width=True):
            st.rerun()

    st.markdown("---")

    # Load data for filter options
    df_all = load_deals()

    search_term = st.text_input("Search", placeholder="Buyer, target, headline...")

    sectors_available = sorted(df_all["Sector"].unique().tolist()) if not df_all.empty else []
    selected_sector = st.selectbox("Sector", ["All"] + sectors_available)

    geos_available = sorted(df_all["Geography"].unique().tolist()) if not df_all.empty else []
    selected_geo = st.selectbox("Geography", ["All"] + geos_available)

    st.markdown("**Enterprise Value ($M)**")
    ev_range = st.slider("EV Range", 10, 500, (10, 500), step=5, label_visibility="collapsed")

    st.markdown("**Date Range**")
    date_col1, date_col2 = st.columns(2)
    with date_col1:
        date_from = st.date_input("From", value=date(2025, 1, 1), label_visibility="collapsed")
    with date_col2:
        date_to = st.date_input("To", value=date.today(), label_visibility="collapsed")


# ─────────────────────────────────────────────
# Apply filters
# ─────────────────────────────────────────────
df = df_all.copy()

if not df.empty:
    if search_term:
        mask = (
            df["Target"].str.contains(search_term, case=False, na=False)
            | df["Buyer"].str.contains(search_term, case=False, na=False)
            | df["Headline"].str.contains(search_term, case=False, na=False)
            | df["Seller"].str.contains(search_term, case=False, na=False)
        )
        df = df[mask]

    if selected_sector != "All":
        df = df[df["Sector"] == selected_sector]

    if selected_geo != "All":
        df = df[df["Geography"] == selected_geo]

    df = df[
        (df["Deal Value ($M)"].isna())
        | ((df["Deal Value ($M)"] >= ev_range[0]) & (df["Deal Value ($M)"] <= ev_range[1]))
    ]

    df = df[
        (df["Date"].isna())
        | ((df["Date"] >= date_from) & (df["Date"] <= date_to))
    ]


# ─────────────────────────────────────────────
# Plotly theme defaults
# ─────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, system-ui, sans-serif", size=12, color="#334155"),
    margin=dict(l=40, r=20, t=10, b=40),
    hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#e2e8f0"),
)


def format_currency(val):
    if pd.isna(val):
        return "N/A"
    if val >= 1000:
        return f"${val/1000:.1f}B"
    return f"${val:.0f}M"


def format_multiple(val):
    if pd.isna(val):
        return "N/A"
    return f"{val:.1f}x"


# ─────────────────────────────────────────────
# Tabs
# ─────────────────────────────────────────────
tab_dashboard, tab_deals = st.tabs(["📊 Dashboard", "📋 Deal Pipeline"])


# ═════════════════════════════════════════════
# TAB 1: DASHBOARD
# ═════════════════════════════════════════════
with tab_dashboard:
    if df.empty:
        st.info("No deals match your current filters. Try adjusting or clearing filters.")
    else:
        # ── KPI Cards ──
        total_deals = len(df)
        total_value = df["Deal Value ($M)"].sum()
        avg_value = df["Deal Value ($M)"].mean()
        ebitda_vals = df["EV/EBITDA"].dropna()
        median_ebitda = ebitda_vals.median() if len(ebitda_vals) > 0 else None

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label" style="color: #3b82f6;">Total Deals</div>
                <div class="kpi-value">{total_deals}</div>
                <div class="kpi-sub">in pipeline</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label" style="color: #10b981;">Total Deal Value</div>
                <div class="kpi-value">{format_currency(total_value)}</div>
                <div class="kpi-sub">aggregate EV</div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label" style="color: #8b5cf6;">Avg Enterprise Value</div>
                <div class="kpi-value">{format_currency(avg_value)}</div>
                <div class="kpi-sub">per deal</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            med_str = format_multiple(median_ebitda) if median_ebitda else "—"
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label" style="color: #f59e0b;">Median EV/EBITDA</div>
                <div class="kpi-value">{med_str}</div>
                <div class="kpi-sub">deal multiple</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<div style='height: 1.25rem'></div>", unsafe_allow_html=True)

        # ── Row 2: Deal Flow + Sector ──
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown('<div class="chart-box"><div class="chart-title">Deal Flow by Month</div>', unsafe_allow_html=True)
            df_monthly = df.dropna(subset=["Date"]).copy()
            if not df_monthly.empty:
                df_monthly["Month"] = pd.to_datetime(df_monthly["Date"]).dt.to_period("M").astype(str)
                monthly_counts = df_monthly.groupby("Month").size().reset_index(name="Deals")
                fig = px.bar(monthly_counts, x="Month", y="Deals", color_discrete_sequence=["#3b82f6"])
                fig.update_layout(**PLOTLY_LAYOUT, height=300, xaxis_title="", yaxis_title="")
                fig.update_traces(marker_cornerradius=5)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("No date data available")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_right:
            st.markdown('<div class="chart-box"><div class="chart-title">Deals by Sector</div>', unsafe_allow_html=True)
            sector_counts = df.groupby("Sector").size().reset_index(name="Count")
            color_map = {s: SECTOR_COLORS.get(s, "#94a3b8") for s in sector_counts["Sector"]}
            fig = px.pie(
                sector_counts, values="Count", names="Sector",
                hole=0.45, color="Sector", color_discrete_map=color_map,
            )
            fig.update_layout(**PLOTLY_LAYOUT, height=300, showlegend=True,
                              legend=dict(font_size=10, orientation="v", x=1.02))
            fig.update_traces(textposition="inside", textinfo="label+value",
                              textfont_size=10, pull=[0.02] * len(sector_counts))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<div style='height: 0.75rem'></div>", unsafe_allow_html=True)

        # ── Row 3: Deal Size Distribution + Multiples Scatter ──
        col_left2, col_right2 = st.columns(2)

        with col_left2:
            st.markdown('<div class="chart-box"><div class="chart-title">Deal Size Distribution</div>', unsafe_allow_html=True)
            df_valued = df.dropna(subset=["Deal Value ($M)"])
            if not df_valued.empty:
                bins = [10, 50, 100, 250, 500]
                labels = ["$10-50M", "$50-100M", "$100-250M", "$250-500M"]
                df_valued = df_valued.copy()
                df_valued["Bucket"] = pd.cut(df_valued["Deal Value ($M)"], bins=bins, labels=labels, include_lowest=True)
                bucket_counts = df_valued.groupby("Bucket", observed=True).size().reset_index(name="Count")
                fig = px.bar(
                    bucket_counts, x="Bucket", y="Count",
                    color_discrete_sequence=["#8b5cf6"],
                )
                fig.update_layout(**PLOTLY_LAYOUT, height=300, xaxis_title="", yaxis_title="")
                fig.update_traces(marker_cornerradius=5)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("No deal value data")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_right2:
            st.markdown('<div class="chart-box"><div class="chart-title">Valuation Multiples (EV/EBITDA vs Deal Size)</div>', unsafe_allow_html=True)
            df_mult = df.dropna(subset=["EV/EBITDA", "Deal Value ($M)"])
            if not df_mult.empty:
                color_map_scatter = {s: SECTOR_COLORS.get(s, "#94a3b8") for s in df_mult["Sector"].unique()}
                fig = px.scatter(
                    df_mult, x="Deal Value ($M)", y="EV/EBITDA",
                    color="Sector", color_discrete_map=color_map_scatter,
                    hover_data=["Target", "Buyer"],
                    size="Deal Value ($M)", size_max=18, opacity=0.8,
                )
                fig.update_layout(**PLOTLY_LAYOUT, height=300,
                                  xaxis_title="Deal Value ($M)", yaxis_title="EV/EBITDA",
                                  legend=dict(font_size=9, orientation="h", y=-0.2))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("No multiples data")
            st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<div style='height: 0.75rem'></div>", unsafe_allow_html=True)

        # ── Row 4: Geography + Trend ──
        col_left3, col_right3 = st.columns(2)

        with col_left3:
            st.markdown('<div class="chart-box"><div class="chart-title">Deals by Geography (Top 10)</div>', unsafe_allow_html=True)
            geo_counts = (
                df[df["Geography"] != "Not Specified"]
                .groupby("Geography").size()
                .reset_index(name="Count")
                .sort_values("Count", ascending=True)
                .tail(10)
            )
            if not geo_counts.empty:
                fig = px.bar(
                    geo_counts, y="Geography", x="Count", orientation="h",
                    color_discrete_sequence=["#10b981"],
                )
                fig.update_layout(**PLOTLY_LAYOUT, height=300, xaxis_title="", yaxis_title="")
                fig.update_traces(marker_cornerradius=5)
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("No geography data")
            st.markdown('</div>', unsafe_allow_html=True)

        with col_right3:
            st.markdown('<div class="chart-box"><div class="chart-title">Multiples Trend Over Time</div>', unsafe_allow_html=True)
            df_trend = df.dropna(subset=["Date"]).copy()
            df_trend_ebitda = df_trend.dropna(subset=["EV/EBITDA"])
            if not df_trend_ebitda.empty:
                df_trend_ebitda["Month"] = pd.to_datetime(df_trend_ebitda["Date"]).dt.to_period("M").astype(str)
                monthly_mult = df_trend_ebitda.groupby("Month").agg(
                    avg_ebitda=("EV/EBITDA", "mean"),
                    avg_revenue=("EV/Revenue", "mean"),
                ).reset_index()
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=monthly_mult["Month"], y=monthly_mult["avg_ebitda"].round(1),
                    mode="lines+markers", name="EV/EBITDA",
                    line=dict(color="#3b82f6", width=2.5),
                    marker=dict(size=7),
                ))
                if monthly_mult["avg_revenue"].notna().any():
                    fig.add_trace(go.Scatter(
                        x=monthly_mult["Month"], y=monthly_mult["avg_revenue"].round(1),
                        mode="lines+markers", name="EV/Revenue",
                        line=dict(color="#8b5cf6", width=2.5),
                        marker=dict(size=7),
                    ))
                fig.update_layout(**PLOTLY_LAYOUT, height=300,
                                  legend=dict(font_size=10, orientation="h", y=-0.2))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("No trend data")
            st.markdown('</div>', unsafe_allow_html=True)


# ═════════════════════════════════════════════
# TAB 2: DEAL TABLE
# ═════════════════════════════════════════════
with tab_deals:
    if df.empty:
        st.info("No deals match your current filters.")
    else:
        st.markdown(f"**{len(df)} deal{'s' if len(df) != 1 else ''}** matching current filters")

        # Display table
        display_df = df[[
            "Date", "Target", "Buyer", "Sector",
            "Deal Value ($M)", "EV/EBITDA", "EV/Revenue", "Geography", "Confidence"
        ]].copy()

        st.dataframe(
            display_df,
            column_config={
                "Date": st.column_config.DateColumn("Date", format="MMM D, YYYY", width="small"),
                "Target": st.column_config.TextColumn("Target", width="medium"),
                "Buyer": st.column_config.TextColumn("Buyer", width="medium"),
                "Sector": st.column_config.TextColumn("Sector", width="small"),
                "Deal Value ($M)": st.column_config.NumberColumn("Deal Value", format="$%.0fM", width="small"),
                "EV/EBITDA": st.column_config.NumberColumn("EV/EBITDA", format="%.1fx", width="small"),
                "EV/Revenue": st.column_config.NumberColumn("EV/Rev", format="%.1fx", width="small"),
                "Geography": st.column_config.TextColumn("Geography", width="small"),
                "Confidence": st.column_config.ProgressColumn("Confidence", min_value=0, max_value=1, width="small"),
            },
            hide_index=True,
            use_container_width=True,
            height=600,
        )

        # ── Deal detail expander ──
        st.markdown("---")
        st.markdown("### Deal Details")

        deal_options = df[["id", "Target", "Buyer", "Date"]].copy()
        deal_options["label"] = deal_options.apply(
            lambda r: f"{r['Target']} ← {r['Buyer']} ({r['Date']})", axis=1
        )
        selected_label = st.selectbox("Select a deal to inspect", deal_options["label"].tolist())

        if selected_label:
            row = df[deal_options["label"] == selected_label].iloc[0]
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"""
                <div class="deal-detail">
                    <dt>Target</dt><dd>{row['Target']}</dd>
                    <dt>Buyer</dt><dd>{row['Buyer']}</dd>
                    <dt>Seller</dt><dd>{row['Seller']}</dd>
                    <dt>Deal Date</dt><dd>{row['Date']}</dd>
                </div>""", unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class="deal-detail">
                    <dt>Deal Value</dt><dd>{format_currency(row['Deal Value ($M)'])}</dd>
                    <dt>EV/EBITDA</dt><dd>{format_multiple(row['EV/EBITDA'])}</dd>
                    <dt>EV/Revenue</dt><dd>{format_multiple(row['EV/Revenue'])}</dd>
                    <dt>Confidence</dt><dd>{row['Confidence']:.0%}</dd>
                </div>""", unsafe_allow_html=True)
            with c3:
                st.markdown(f"""
                <div class="deal-detail">
                    <dt>Sector</dt><dd>{row['Sector']}</dd>
                    <dt>Geography</dt><dd>{row['Geography']}</dd>
                </div>""", unsafe_allow_html=True)
                if row["Source URL"]:
                    st.link_button("View Press Release", row["Source URL"])

            if row["Headline"]:
                st.caption(row["Headline"])
