import streamlit as st
import pandas as pd
import json

from IntradayCalculations import run_complete_analysis

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Trading Intelligence",
    page_icon="📈",
    layout="wide"
)

# ==========================================
# HELPER
# ==========================================

def show_dict(data):
    df = pd.DataFrame(
        list(data.items()),
        columns=["Metric", "Value"]
    )

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# HEADER
# ==========================================

st.title("📈 AI Trading Intelligence Dashboard")

st.caption(
    "Professional Multi-Timeframe Market Analysis Engine"
)

# ==========================================
# INPUT
# ==========================================

col1, col2 = st.columns([5,1])

with col1:
    symbol = st.text_input(
        "Symbol",
        value="TCS.NS"
    )

with col2:
    analyze = st.button(
        "Analyze",
        use_container_width=True
    )

# ==========================================
# RUN
# ==========================================

if analyze:

    with st.spinner("Analyzing..."):
        result = run_complete_analysis(symbol)

    stock = result["stock_info"]

    # ======================================
    # TOP METRICS
    # ======================================

    c1,c2,c3,c4,c5 = st.columns(5)

    c1.metric(
        "Current Price",
        stock["current_price"]
    )

    c2.metric(
        "% Change",
        stock["percent_change"]
    )

    c3.metric(
        "Sector",
        stock["sector"]
    )

    c4.metric(
        "52W High",
        stock["fifty_two_week_high"]
    )

    c5.metric(
        "52W Low",
        stock["fifty_two_week_low"]
    )

    # ======================================
    # TABS
    # ======================================

    tabs = st.tabs([
        "Overview",
        "Indicators",
        "Structure",
        "Volume",
        "Relative Strength",
        "Sector",
        "Patterns",
        "Volatility",
        "Raw JSON"
    ])

    # ======================================
    # OVERVIEW
    # ======================================

    with tabs[0]:

        st.subheader("Stock Information")
        show_dict(result["stock_info"])

        st.subheader("Dataset Information")
        show_dict(result["dataset_info"])

        st.subheader("Market Context")
        show_dict(result["market_context"])

    # ======================================
    # INDICATORS
    # ======================================

    with tabs[1]:

        col1,col2 = st.columns(2)

        with col1:
            st.subheader("Daily Indicators")
            show_dict(result["daily_indicators"])

            st.subheader("Hourly Indicators")
            show_dict(result["hourly_indicators"])

        with col2:
            st.subheader("15M Indicators")
            show_dict(result["intraday_15m_indicators"])

            st.subheader("5M Indicators")
            show_dict(result["intraday_5m_indicators"])

    # ======================================
    # STRUCTURE
    # ======================================

    with tabs[2]:

        col1,col2 = st.columns(2)

        with col1:

            st.subheader("Daily Structure")
            show_dict(result["daily_structure"])

            st.subheader("Hourly Structure")
            show_dict(result["hourly_structure"])

        with col2:

            st.subheader("15M Structure")
            show_dict(result["intraday_15m_structure"])

            st.subheader("5M Structure")
            show_dict(result["intraday_5m_structure"])

    # ======================================
    # VOLUME
    # ======================================

    with tabs[3]:

        col1,col2 = st.columns(2)

        with col1:

            st.subheader("Daily Volume")
            show_dict(result["daily_volume"])

            st.subheader("Hourly Volume")
            show_dict(result["hourly_volume"])

        with col2:

            st.subheader("15M Volume")
            show_dict(result["intraday_15m_volume"])

            st.subheader("5M Volume")
            show_dict(result["intraday_5m_volume"])

    # ======================================
    # RELATIVE STRENGTH
    # ======================================

    with tabs[4]:

        st.subheader("Relative Strength vs Nifty")

        show_dict(
            result["relative_strength_nifty"]
        )

    # ======================================
    # SECTOR
    # ======================================

    with tabs[5]:

        st.subheader("Sector Strength")

        show_dict(
            result["sector_strength"]
        )

    # ======================================
    # PATTERNS
    # ======================================

    with tabs[6]:

        col1,col2 = st.columns(2)

        with col1:

            st.subheader("Chart Patterns")

            show_dict(
                result["pattern_5m"]
            )

            show_dict(
                result["pattern_15m"]
            )

        with col2:

            st.subheader("Candlestick Patterns")

            show_dict(
                result["candlestick_5m"]
            )

            show_dict(
                result["candlestick_15m"]
            )

    # ======================================
    # VOLATILITY
    # ======================================

    with tabs[7]:

        col1,col2,col3 = st.columns(3)

        with col1:

            st.subheader("5M")

            show_dict(
                result["volatility_regime_5m"]
            )

        with col2:

            st.subheader("15M")

            show_dict(
                result["volatility_regime_15m"]
            )

        with col3:

            st.subheader("Hourly")

            show_dict(
                result["volatility_regime_hourly"]
            )

    # ======================================
    # RAW JSON
    # ======================================

    with tabs[8]:

        st.json(result)