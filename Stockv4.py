import streamlit as st
from stockv3 import run_complete_analysis

st.set_page_config(layout="wide")

st.title("AI Stock Analysis Engine")

# ==================================
# INPUT
# ==================================

col1, col2 = st.columns([3,1])

with col1:
    symbol = st.text_input(
        "Enter NSE Symbol",
        value="TCS.NS"
    )

with col2:
    analyze_btn = st.button(
        "Analyze Stock",
        use_container_width=True
    )

st.divider()

# ==================================
# OVERVIEW
# ==================================

st.header("Stock Overview")

c1,c2,c3,c4,c5 = st.columns(5)

price_card = c1.empty()
change_card = c2.empty()
sector_card = c3.empty()
industry_card = c4.empty()
marketcap_card = c5.empty()

# ==================================
# TABS
# ==================================

tab1,tab2,tab3,tab4,tab5,tab6,tab7 = st.tabs([
    "Indicators",
    "Market Structure",
    "Volume",
    "Market Context",
    "Sector Strength",
    "Trade Setup",
    "Risk Management"
])

# ==================================
# INDICATORS
# ==================================

with tab1:

    st.subheader("Daily Indicators")
    daily_indicator_table = st.empty()

    st.subheader("Hourly Indicators")
    hourly_indicator_table = st.empty()

    st.subheader("15M Indicators")
    tf15_indicator_table = st.empty()

    st.subheader("5M Indicators")
    tf5_indicator_table = st.empty()

# ==================================
# MARKET STRUCTURE
# ==================================

with tab2:

    daily_structure = st.empty()
    hourly_structure = st.empty()
    tf15_structure = st.empty()
    tf5_structure = st.empty()

# ==================================
# VOLUME
# ==================================

with tab3:

    daily_volume = st.empty()
    hourly_volume = st.empty()
    tf15_volume = st.empty()
    tf5_volume = st.empty()

# ==================================
# MARKET CONTEXT
# ==================================

with tab4:

    market_context = st.empty()

# ==================================
# SECTOR STRENGTH
# ==================================

with tab5:

    sector_strength = st.empty()
    rs_nifty = st.empty()

# ==================================
# TRADE SETUP
# ==================================

with tab6:

    trade_setup = st.empty()

    setup_quality = st.empty()

    confidence = st.empty()

# ==================================
# RISK MANAGEMENT
# ==================================

with tab7:

    risk_management = st.empty()

# ==================================
# ANALYZE BUTTON
# ==================================

if analyze_btn:

    with st.spinner("Running Analysis..."):

        # Call your engine
        result = run_complete_analysis(symbol)
        print("This is my output ")
        print(result)
        # -------------------
        # Overview
        # -------------------

        stock = result["stock_info"]

        price_card.metric(
            "Current Price",
            stock["current_price"]
        )

        change_card.metric(
            "% Change",
            stock["percent_change"]
        )

        sector_card.metric(
            "Sector",
            stock["sector"]
        )

        industry_card.metric(
            "Industry",
            stock["industry"]
        )

        marketcap_card.metric(
            "Market Cap",
            stock["market_cap"]
        )

        # -------------------
        # Indicators
        # -------------------

        daily_indicator_table.dataframe(
            result["daily_indicators"]
        )

        hourly_indicator_table.dataframe(
            result["hourly_indicators"]
        )

        tf15_indicator_table.dataframe(
            result["intraday_15m_indicators"]
        )

        tf5_indicator_table.dataframe(
            result["intraday_5m_indicators"]
        )

        # -------------------
        # Structure
        # -------------------

        daily_structure.dataframe(
            result["daily_structure"]
        )

        hourly_structure.dataframe(
            result["hourly_structure"]
        )

        tf15_structure.dataframe(
            result["intraday_15m_structure"]
        )

        tf5_structure.dataframe(
            result["intraday_5m_structure"]
        )

        # -------------------
        # Volume
        # -------------------

        daily_volume.dataframe(
            result["daily_volume"]
        )

        hourly_volume.dataframe(
            result["hourly_volume"]
        )

        tf15_volume.dataframe(
            result["intraday_15m_volume"]
        )

        tf5_volume.dataframe(
            result["intraday_5m_volume"]
        )

        # -------------------
        # Market Context
        # -------------------

        market_context.dataframe(
            result["market_context"]
        )

        # -------------------
        # Sector Strength
        # -------------------

        sector_strength.dataframe(
            result["sector_strength"]
        )

        rs_nifty.dataframe(
            result["relative_strength_nifty"]
        )

        # -------------------
        # Trade Setup
        # -------------------

        trade_setup.dataframe(
            result["trade_setup"]
        )

        # -------------------
        # Risk Management
        # -------------------

        risk_management.dataframe(
            result["risk_management"]
        )