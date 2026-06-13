
import streamlit as st
import pandas as pd

# from stockv3 import run_complete_analysis
from IntradayCalculations import run_complete_analysis
# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Stock Analysis Engine",
    page_icon="📈",
    layout="wide"
)

# ==========================================
# HELPERS
# ==========================================

def display_dict_section(title, data):

    st.markdown("---")
    st.subheader(title)

    if not data:
        st.warning("No data available")
        return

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

st.title("📈 AI Stock Analysis Dashboard")

st.caption(
    "Multi-Timeframe Technical Analysis Engine"
)

# ==========================================
# INPUT
# ==========================================

col1, col2 = st.columns([4,1])

with col1:
    symbol = st.text_input(
        "Enter Symbol",
        value="TCS.NS"
    )

with col2:
    analyze_btn = st.button(
        "Analyze",
        use_container_width=True
    )

# ==========================================
# RUN ANALYSIS
# ==========================================

if analyze_btn:

    with st.spinner("Running Analysis..."):

        result = run_complete_analysis(symbol)

    # ======================================
    # TOP SUMMARY
    # ======================================

    stock = result["stock_info"]

    setup = result["trade_setup"]

    c1,c2,c3,c4,c5 = st.columns(5)

    with c1:
        st.metric(
            "Current Price",
            stock["current_price"]
        )

    with c2:
        st.metric(
            "% Change",
            stock["percent_change"]
        )

    with c3:
        st.metric(
            "Trade Setup",
            setup["setup"]
        )

    with c4:
        st.metric(
            "Confidence",
            setup["confidence"]
        )

    with c5:
        st.metric(
            "Quality",
            setup["quality"]
        )

    # ======================================
    # BASIC INFO
    # ======================================

    display_dict_section(
        "Stock Information",
        result["stock_info"]
    )

    display_dict_section(
        "Dataset Information",
        result["dataset_info"]
    )

    # ======================================
    # INDICATORS
    # ======================================

    display_dict_section(
        "Daily Indicators",
        result["daily_indicators"]
    )

    display_dict_section(
        "Hourly Indicators",
        result["hourly_indicators"]
    )

    display_dict_section(
        "15 Minute Indicators",
        result["intraday_15m_indicators"]
    )

    display_dict_section(
        "5 Minute Indicators",
        result["intraday_5m_indicators"]
    )

    # ======================================
    # MARKET STRUCTURE
    # ======================================

    display_dict_section(
        "Daily Market Structure",
        result["daily_structure"]
    )

    display_dict_section(
        "Hourly Market Structure",
        result["hourly_structure"]
    )

    display_dict_section(
        "15 Minute Market Structure",
        result["intraday_15m_structure"]
    )

    display_dict_section(
        "5 Minute Market Structure",
        result["intraday_5m_structure"]
    )

    # ======================================
    # VOLUME
    # ======================================

    display_dict_section(
        "Daily Volume Analysis",
        result["daily_volume"]
    )

    display_dict_section(
        "Hourly Volume Analysis",
        result["hourly_volume"]
    )

    display_dict_section(
        "15 Minute Volume Analysis",
        result["intraday_15m_volume"]
    )

    display_dict_section(
        "5 Minute Volume Analysis",
        result["intraday_5m_volume"]
    )

    # ======================================
    # MARKET CONTEXT
    # ======================================

    display_dict_section(
        "Market Context",
        result["market_context"]
    )

    # ======================================
    # PATTERNS
    # ======================================

    display_dict_section(
        "Pattern Recognition 5M",
        result["pattern_5m"]
    )

    display_dict_section(
        "Pattern Recognition 15M",
        result["pattern_15m"]
    )

    # ======================================
    # SECTOR STRENGTH
    # ======================================

    display_dict_section(
        "Sector Strength",
        result["sector_strength"]
    )

    display_dict_section(
        "Relative Strength vs Nifty",
        result["relative_strength_nifty"]
    )

    # ======================================
    # TREND REGIMES
    # ======================================

    display_dict_section(
        "Trend Regime 5M",
        result["trend_regime_5m"]
    )

    display_dict_section(
        "Trend Regime 15M",
        result["trend_regime_15m"]
    )

    display_dict_section(
        "Trend Regime Hourly",
        result["trend_regime_hourly"]
    )

    # ======================================
    # ALIGNMENT
    # ======================================

    display_dict_section(
        "Multi Timeframe Alignment",
        result["timeframe_alignment"]
    )

    # ======================================
    # TRADE SETUP
    # ======================================

    display_dict_section(
        "Trade Setup",
        result["trade_setup"]
    )

    # ======================================
    # CANDLESTICKS
    # ======================================

    display_dict_section(
        "Candlestick Patterns 5M",
        result["candlestick_5m"]
    )

    display_dict_section(
        "Candlestick Patterns 15M",
        result["candlestick_15m"]
    )

    # ======================================
    # VOLATILITY
    # ======================================

    display_dict_section(
        "Volatility Regime 5M",
        result["volatility_regime_5m"]
    )

    display_dict_section(
        "Volatility Regime 15M",
        result["volatility_regime_15m"]
    )

    display_dict_section(
        "Volatility Regime Hourly",
        result["volatility_regime_hourly"]
    )

    # ======================================
    # RISK MANAGEMENT
    # ======================================

    display_dict_section(
        "Risk Management",
        result["risk_management"]
    )

    # ======================================
    # RAW JSON
    # ======================================

    st.markdown("---")
    st.subheader("Master Analysis JSON")

    st.json(result)
