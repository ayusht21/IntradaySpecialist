# Node 1 - Data Engine

# Required packages:

# pip install yfinance pandas numpy

import yfinance as yf
import pandas as pd
import numpy as np
import json

# ============================================

# INPUT

# ============================================

symbol = "TATAPOWER.NS"  # Replace with n8n variable later

# ============================================

# HELPER FUNCTION

# ============================================

def dataframe_to_json(df, max_rows=None):
    if df is None or len(df) == 0:
        return []


    df = df.reset_index()

    if max_rows:
        df = df.tail(max_rows)

    records = []

    for _, row in df.iterrows():

        date_col = df.columns[0]

        records.append({
            "date": str(row[date_col]),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"])
        })

    return records


# ============================================

# FETCH STOCK

# ============================================

try:


    stock = yf.Ticker(symbol)

    info = stock.info

    # ----------------------------------------
    # DAILY DATA
    # ----------------------------------------

    daily_5y = stock.history(
        period="5y",
        interval="1d",
        auto_adjust=True
    )

    daily_1y = stock.history(
        period="1y",
        interval="1d",
        auto_adjust=True
    )

    # ----------------------------------------
    # HOURLY DATA
    # ----------------------------------------

    hourly_1h = stock.history(
        period="730d",
        interval="1h",
        auto_adjust=True
    )

    # ----------------------------------------
    # INTRADAY DATA
    # ----------------------------------------

    intraday_15m = stock.history(
        period="60d",
        interval="15m",
        auto_adjust=True
    )

    intraday_5m = stock.history(
        period="30d",
        interval="5m",
        auto_adjust=True
    )

    # ========================================
    # STOCK INFO
    # ========================================

    current_price = info.get("currentPrice")

    previous_close = info.get("previousClose")

    market_cap = info.get("marketCap")

    fifty_two_week_high = info.get("fiftyTwoWeekHigh")

    fifty_two_week_low = info.get("fiftyTwoWeekLow")

    average_volume = info.get("averageVolume")

    sector = info.get("sector")

    industry = info.get("industry")

    company_name = info.get("longName")

    if current_price and previous_close:

        percent_change = round(
            ((current_price - previous_close) / previous_close) * 100,
            2
        )

    else:

        percent_change = None

    # ========================================
    # OUTPUT
    # ========================================

    output = {

        "symbol": symbol,

        "company_name": company_name,

        "stock_info": {

            "current_price": current_price,

            "previous_close": previous_close,

            "percent_change": percent_change,

            "market_cap": market_cap,

            "fifty_two_week_high": fifty_two_week_high,

            "fifty_two_week_low": fifty_two_week_low,

            "average_volume": average_volume,

            "sector": sector,

            "industry": industry

        },

        "dataset_info": {

            "daily_5y_rows": len(daily_5y),

            "daily_1y_rows": len(daily_1y),

            "hourly_1h_rows": len(hourly_1h),

            "intraday_15m_rows": len(intraday_15m),

            "intraday_5m_rows": len(intraday_5m)

        },

        # Full datasets for later nodes

        "daily_5y": dataframe_to_json(daily_5y),

        "daily_1y": dataframe_to_json(daily_1y),

        "hourly_1h": dataframe_to_json(hourly_1h),

        "intraday_15m": dataframe_to_json(intraday_15m),

        "intraday_5m": dataframe_to_json(intraday_5m)

    }

    print(json.dumps(output))


except Exception as e:
    print(json.dumps({
        "status": "error",
        "symbol": symbol,
        "message": str(e)
    }))





# ========================================

# INDICATOR ENGINE

# ========================================

from ta.trend import EMAIndicator
from ta.trend import MACD
from ta.trend import ADXIndicator

from ta.momentum import RSIIndicator

from ta.volatility import AverageTrueRange
from ta.volatility import BollingerBands

def calculate_indicators(df):


    result = {}

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"]

    # ====================================
    # CURRENT PRICE
    # ====================================

    result["current_price"] = round(
        float(close.iloc[-1]),
        2
    )

    # ====================================
    # EMA
    # ====================================

    result["ema9"] = round(
        EMAIndicator(close, window=9)
        .ema_indicator()
        .iloc[-1],
        2
    )

    result["ema20"] = round(
        EMAIndicator(close, window=20)
        .ema_indicator()
        .iloc[-1],
        2
    )

    result["ema50"] = round(
        EMAIndicator(close, window=50)
        .ema_indicator()
        .iloc[-1],
        2
    )

    result["ema100"] = round(
        EMAIndicator(close, window=100)
        .ema_indicator()
        .iloc[-1],
        2
    )

    result["ema200"] = round(
        EMAIndicator(close, window=200)
        .ema_indicator()
        .iloc[-1],
        2
    )

    # ====================================
    # EMA ALIGNMENT
    # ====================================

    if (
        result["ema9"] >
        result["ema20"] >
        result["ema50"]
    ):

        result["ema_alignment"] = "bullish"

    elif (
        result["ema9"] <
        result["ema20"] <
        result["ema50"]
    ):

        result["ema_alignment"] = "bearish"

    else:

        result["ema_alignment"] = "neutral"

    # ====================================
    # RSI
    # ====================================

    result["rsi14"] = round(
        RSIIndicator(
            close,
            window=14
        ).rsi().iloc[-1],
        2
    )

    result["rsi21"] = round(
        RSIIndicator(
            close,
            window=21
        ).rsi().iloc[-1],
        2
    )

    # ====================================
    # MACD
    # ====================================

    macd = MACD(close)

    result["macd"] = round(
        macd.macd().iloc[-1],
        2
    )

    result["macd_signal"] = round(
        macd.macd_signal().iloc[-1],
        2
    )

    result["macd_histogram"] = round(
        macd.macd_diff().iloc[-1],
        2
    )

    # ====================================
    # ADX
    # ====================================

    adx = ADXIndicator(
        high=high,
        low=low,
        close=close,
        window=14
    )

    result["adx"] = round(
        adx.adx().iloc[-1],
        2
    )

    result["di_plus"] = round(
        adx.adx_pos().iloc[-1],
        2
    )

    result["di_minus"] = round(
        adx.adx_neg().iloc[-1],
        2
    )

    # ====================================
    # ATR
    # ====================================

    atr = AverageTrueRange(
        high=high,
        low=low,
        close=close,
        window=14
    )

    result["atr"] = round(
        atr.average_true_range().iloc[-1],
        2
    )

    # ====================================
    # BOLLINGER BANDS
    # ====================================

    bb = BollingerBands(
        close=close,
        window=20,
        window_dev=2
    )

    result["bb_upper"] = round(
        bb.bollinger_hband().iloc[-1],
        2
    )

    result["bb_middle"] = round(
        bb.bollinger_mavg().iloc[-1],
        2
    )

    result["bb_lower"] = round(
        bb.bollinger_lband().iloc[-1],
        2
    )

    # ====================================
    # VWAP
    # ====================================

    typical_price = (
        high +
        low +
        close
    ) / 3

    cumulative_tp_volume = (
        typical_price *
        volume
    ).cumsum()

    cumulative_volume = (
        volume
    ).cumsum()

    vwap = (
        cumulative_tp_volume /
        cumulative_volume
    )

    result["vwap"] = round(
        vwap.iloc[-1],
        2
    )

    result["above_vwap"] = bool(
        close.iloc[-1] >
        vwap.iloc[-1]
    )

    # ====================================
    # DISTANCE FROM EMA20
    # ====================================

    result["distance_from_ema20_percent"] = round(
        (
            (
                close.iloc[-1]
                - result["ema20"]
            )
            /
            result["ema20"]
        )
        * 100,
        2
    )

    return result


# ========================================

# CALCULATE FOR ALL TIMEFRAMES

# ========================================

daily_indicators = calculate_indicators(
daily_1y
)

hourly_indicators = calculate_indicators(
hourly_1h
)

intraday_15m_indicators = calculate_indicators(
intraday_15m
)

intraday_5m_indicators = calculate_indicators(
intraday_5m
)

print("\nDAILY INDICATORS")
print(json.dumps(daily_indicators, indent=4))

print("\nHOURLY INDICATORS")
print(json.dumps(hourly_indicators, indent=4))

print("\n15M INDICATORS")
print(json.dumps(intraday_15m_indicators, indent=4))

print("\n5M INDICATORS")
print(json.dumps(intraday_5m_indicators, indent=4))


# ========================================

# MARKET STRUCTURE ENGINE

# ========================================

from scipy.signal import find_peaks

def calculate_market_structure(df):


    result = {}

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    open_price = df["Open"]

    current_price = float(close.iloc[-1])

    # ====================================
    # SWING HIGHS
    # ====================================

    peak_indexes, _ = find_peaks(
        high,
        distance=5
    )

    swing_highs = high.iloc[peak_indexes]

    if len(swing_highs) > 0:

        result["swing_high"] = round(
            float(swing_highs.iloc[-1]),
            2
        )

        result["major_resistance"] = round(
            float(swing_highs.max()),
            2
        )

        result["minor_resistance"] = round(
            float(swing_highs.iloc[-1]),
            2
        )

    else:

        result["swing_high"] = None
        result["major_resistance"] = None
        result["minor_resistance"] = None

    # ====================================
    # SWING LOWS
    # ====================================

    trough_indexes, _ = find_peaks(
        -low,
        distance=5
    )

    swing_lows = low.iloc[trough_indexes]

    if len(swing_lows) > 0:

        result["swing_low"] = round(
            float(swing_lows.iloc[-1]),
            2
        )

        result["major_support"] = round(
            float(swing_lows.min()),
            2
        )

        result["minor_support"] = round(
            float(swing_lows.iloc[-1]),
            2
        )

    else:

        result["swing_low"] = None
        result["major_support"] = None
        result["minor_support"] = None

    # ====================================
    # PREVIOUS DAY LEVELS
    # ====================================

    if len(df) >= 2:

        result["previous_day_high"] = round(
            float(high.iloc[-2]),
            2
        )

        result["previous_day_low"] = round(
            float(low.iloc[-2]),
            2
        )

        result["previous_day_close"] = round(
            float(close.iloc[-2]),
            2
        )

    # ====================================
    # GAP ANALYSIS
    # ====================================

    if len(df) >= 2:

        today_open = float(open_price.iloc[-1])

        previous_close = float(close.iloc[-2])

        gap_percent = (
            (
                today_open -
                previous_close
            )
            /
            previous_close
        ) * 100

        result["gap_percent"] = round(
            gap_percent,
            2
        )

        if gap_percent > 0.5:

            result["gap_type"] = "gap_up"

        elif gap_percent < -0.5:

            result["gap_type"] = "gap_down"

        else:

            result["gap_type"] = "no_gap"

    # ====================================
    # MARKET POSITION
    # ====================================

    support = result["major_support"]
    resistance = result["major_resistance"]

    if support and resistance:

        midpoint = (
            support +
            resistance
        ) / 2

        if current_price > midpoint:

            result["market_position"] = (
                "near_resistance"
            )

        else:

            result["market_position"] = (
                "near_support"
            )

    else:

        result["market_position"] = (
            "unknown"
        )

    # ====================================
    # BREAKOUT DETECTION
    # ====================================

    if resistance and current_price > resistance:

        result["breakout_status"] = (
            "bullish_breakout"
        )

    elif support and current_price < support:

        result["breakout_status"] = (
            "bearish_breakdown"
        )

    else:

        result["breakout_status"] = (
            "inside_range"
        )

    return result


# ========================================

# CALCULATE STRUCTURE

# ========================================

daily_structure = calculate_market_structure(
daily_1y
)

hourly_structure = calculate_market_structure(
hourly_1h
)

intraday_15m_structure = calculate_market_structure(
intraday_15m
)

intraday_5m_structure = calculate_market_structure(
intraday_5m
)

# ========================================

# PRINT RESULTS

# ========================================

print("\nDAILY MARKET STRUCTURE")
print(
json.dumps(
daily_structure,
indent=4
)
)

print("\nHOURLY MARKET STRUCTURE")
print(
json.dumps(
hourly_structure,
indent=4
)
)

print("\n15M MARKET STRUCTURE")
print(
json.dumps(
intraday_15m_structure,
indent=4
)
)

print("\n5M MARKET STRUCTURE")
print(
json.dumps(
intraday_5m_structure,
indent=4
)
)


# ========================================

# VOLUME ANALYSIS ENGINE

# ========================================

def calculate_volume_analysis(df):
    result = {}

    volume = df["Volume"]
    close = df["Close"]

    current_volume = float(
        volume.iloc[-1]
    )

    avg_volume_20 = float(
        volume.tail(20).mean()
    )

    relative_volume = (
        current_volume /
        avg_volume_20
    )

    result["current_volume"] = int(
        current_volume
    )

    result["average_volume_20"] = int(
        avg_volume_20
    )

    result["relative_volume"] = round(
        relative_volume,
        2
    )

    # ==============================
    # VOLUME SPIKE
    # ==============================

    result["volume_spike"] = bool(
        relative_volume > 1.5
    )

    # ==============================
    # VOLUME TREND
    # ==============================

    recent_avg = volume.tail(10).mean()

    older_avg = volume.tail(20).head(10).mean()

    if recent_avg > older_avg:

        result["volume_trend"] = (
            "increasing"
        )

    else:

        result["volume_trend"] = (
            "decreasing"
        )

    # ==============================
    # PRICE CONFIRMATION
    # ==============================

    latest_close = close.iloc[-1]

    previous_close = close.iloc[-2]

    bullish_candle = (
        latest_close >
        previous_close
    )

    bearish_candle = (
        latest_close <
        previous_close
    )

    if bullish_candle and relative_volume > 1.2:

        result[
            "volume_confirmation"
        ] = True

    elif bearish_candle and relative_volume > 1.2:

        result[
            "volume_confirmation"
        ] = True

    else:

        result[
            "volume_confirmation"
        ] = False

    # ==============================
    # INSTITUTIONAL ACTIVITY
    # ==============================

    result[
        "institutional_activity"
    ] = bool(
        relative_volume > 2
    )

    return result


# ========================================

# CALCULATE FOR ALL TIMEFRAMES

# ========================================

daily_volume = calculate_volume_analysis(
daily_1y
)

hourly_volume = calculate_volume_analysis(
hourly_1h
)

intraday_15m_volume = (
calculate_volume_analysis(
intraday_15m
)
)

intraday_5m_volume = (
calculate_volume_analysis(
intraday_5m
)
)

# ========================================

# PRINT RESULTS

# ========================================

print("\nDAILY VOLUME")
print(
json.dumps(
daily_volume,
indent=4
)
)

print("\nHOURLY VOLUME")
print(
json.dumps(
hourly_volume,
indent=4
)
)

print("\n15M VOLUME")
print(
json.dumps(
intraday_15m_volume,
indent=4
)
)

print("\n5M VOLUME")
print(
json.dumps(
intraday_5m_volume,
indent=4
)
)




# ========================================

# MARKET CONTEXT ENGINE

# ========================================

def calculate_market_context():
    result = {}

    # ====================================
    # NIFTY DATA
    # ====================================

    nifty = yf.Ticker("^NSEI")

    nifty_df = nifty.history(
        period="6mo",
        interval="1d"
    )

    nifty_close = nifty_df["Close"]

    nifty_current = float(
        nifty_close.iloc[-1]
    )

    nifty_20ema = float(
        nifty_close
        .ewm(span=20)
        .mean()
        .iloc[-1]
    )

    nifty_50ema = float(
        nifty_close
        .ewm(span=50)
        .mean()
        .iloc[-1]
    )

    if nifty_current > nifty_20ema > nifty_50ema:

        result["nifty_trend"] = (
            "bullish"
        )

    elif nifty_current < nifty_20ema < nifty_50ema:

        result["nifty_trend"] = (
            "bearish"
        )

    else:

        result["nifty_trend"] = (
            "sideways"
        )

    # ====================================
    # BANKNIFTY
    # ====================================

    banknifty = yf.Ticker(
        "^NSEBANK"
    )

    bank_df = banknifty.history(
        period="6mo",
        interval="1d"
    )

    bank_close = bank_df["Close"]

    bank_current = float(
        bank_close.iloc[-1]
    )

    bank_20ema = float(
        bank_close
        .ewm(span=20)
        .mean()
        .iloc[-1]
    )

    bank_50ema = float(
        bank_close
        .ewm(span=50)
        .mean()
        .iloc[-1]
    )

    if bank_current > bank_20ema > bank_50ema:

        result["banknifty_trend"] = (
            "bullish"
        )

    elif bank_current < bank_20ema < bank_50ema:

        result["banknifty_trend"] = (
            "bearish"
        )

    else:

        result["banknifty_trend"] = (
            "sideways"
        )

    # ====================================
    # DAILY CHANGE
    # ====================================

    nifty_change = (
        (
            nifty_close.iloc[-1]
            -
            nifty_close.iloc[-2]
        )
        /
        nifty_close.iloc[-2]
    ) * 100

    result[
        "nifty_daily_change_percent"
    ] = round(
        nifty_change,
        2
    )

    bank_change = (
        (
            bank_close.iloc[-1]
            -
            bank_close.iloc[-2]
        )
        /
        bank_close.iloc[-2]
    ) * 100

    result[
        "banknifty_daily_change_percent"
    ] = round(
        bank_change,
        2
    )

    # ====================================
    # MARKET SENTIMENT
    # ====================================

    bullish_count = 0

    if result["nifty_trend"] == "bullish":

        bullish_count += 1

    if result["banknifty_trend"] == "bullish":

        bullish_count += 1

    if bullish_count == 2:

        result[
            "market_sentiment"
        ] = "strong_bullish"

    elif bullish_count == 1:

        result[
            "market_sentiment"
        ] = "neutral"

    else:

        result[
            "market_sentiment"
        ] = "bearish"

    return result


# ========================================

# EXECUTE

# ========================================

market_context = (
calculate_market_context()
)

# ========================================

# PRINT

# ========================================

print(
"\nMARKET CONTEXT"
)

print(
json.dumps(
market_context,
indent=4
)
)





# ========================================

# SCORING ENGINE

# ========================================

def calculate_score():
    score = 0

    reasons = []

    # ====================================
    # 5M TREND
    # ====================================

    if intraday_5m_indicators["ema_alignment"] == "bullish":

        score += 10

        reasons.append(
            "Bullish EMA alignment on 5M"
        )

    elif intraday_5m_indicators["ema_alignment"] == "bearish":

        score -= 10

        reasons.append(
            "Bearish EMA alignment on 5M"
        )

    # ====================================
    # RSI
    # ====================================

    rsi = intraday_5m_indicators["rsi14"]

    if rsi > 60:

        score += 10

        reasons.append(
            "Strong RSI momentum"
        )

    elif rsi < 40:

        score -= 10

        reasons.append(
            "Weak RSI momentum"
        )

    # ====================================
    # MACD
    # ====================================

    if (
        intraday_5m_indicators["macd"]
        >
        intraday_5m_indicators[
            "macd_signal"
        ]
    ):

        score += 10

        reasons.append(
            "Bullish MACD crossover"
        )

    else:

        score -= 5

    # ====================================
    # ADX
    # ====================================

    if (
        intraday_5m_indicators["adx"]
        > 25
    ):

        score += 10

        reasons.append(
            "Strong trend strength"
        )

    # ====================================
    # VWAP
    # ====================================

    if (
        intraday_5m_indicators[
            "above_vwap"
        ]
    ):

        score += 10

        reasons.append(
            "Price above VWAP"
        )

    # ====================================
    # VOLUME
    # ====================================

    if (
        intraday_5m_volume[
            "volume_spike"
        ]
    ):

        score += 10

        reasons.append(
            "Volume spike detected"
        )

    if (
        intraday_5m_volume[
            "volume_confirmation"
        ]
    ):

        score += 10

        reasons.append(
            "Volume confirms move"
        )

    # ====================================
    # MARKET STRUCTURE
    # ====================================

    breakout = (
        intraday_5m_structure[
            "breakout_status"
        ]
    )

    if breakout == "bullish_breakout":

        score += 15

        reasons.append(
            "Bullish breakout"
        )

    elif breakout == "bearish_breakdown":

        score -= 15

        reasons.append(
            "Bearish breakdown"
        )

    # ====================================
    # MARKET CONTEXT
    # ====================================

    sentiment = (
        market_context[
            "market_sentiment"
        ]
    )

    if sentiment == "strong_bullish":

        score += 15

        reasons.append(
            "Bullish market"
        )

    elif sentiment == "bearish":

        score -= 15

        reasons.append(
            "Weak market"
        )

    # ====================================
    # NORMALIZE
    # ====================================

    score = max(0, min(100, score))

    # ====================================
    # BIAS
    # ====================================

    if score >= 75:

        bias = "LONG"

    elif score <= 30:

        bias = "SHORT"

    else:

        bias = "WAIT"

    confidence = score

    return {

        "score": score,

        "bias": bias,

        "confidence": confidence,

        "reasons": reasons

    }


score_result = calculate_score()

print("\nSCORING ENGINE")

print(
json.dumps(
score_result,
indent=4
)
)



# ========================================

# PATTERN RECOGNITION ENGINE

# ========================================

from scipy.signal import find_peaks

def detect_patterns(df):
    result = {}

    close = df["Close"].values

    highs = df["High"].values

    lows = df["Low"].values

    # ====================================
    # SWING HIGHS
    # ====================================

    peaks, _ = find_peaks(
        highs,
        distance=5
    )

    # ====================================
    # SWING LOWS
    # ====================================

    troughs, _ = find_peaks(
        -lows,
        distance=5
    )

    result["pattern_detected"] = False

    result["pattern_name"] = (
        "None"
    )

    result["pattern_type"] = (
        "Neutral"
    )

    result["confidence"] = 0

    # ====================================
    # DOUBLE TOP
    # ====================================

    if len(peaks) >= 2:

        p1 = highs[peaks[-2]]

        p2 = highs[peaks[-1]]

        diff = abs(
            p1 - p2
        ) / p1

        if diff < 0.01:

            result[
                "pattern_detected"
            ] = True

            result[
                "pattern_name"
            ] = "Double Top"

            result[
                "pattern_type"
            ] = "Bearish"

            result[
                "confidence"
            ] = 80

    # ====================================
    # DOUBLE BOTTOM
    # ====================================

    if len(troughs) >= 2:

        t1 = lows[troughs[-2]]

        t2 = lows[troughs[-1]]

        diff = abs(
            t1 - t2
        ) / t1

        if diff < 0.01:

            result[
                "pattern_detected"
            ] = True

            result[
                "pattern_name"
            ] = "Double Bottom"

            result[
                "pattern_type"
            ] = "Bullish"

            result[
                "confidence"
            ] = 80

    # ====================================
    # HIGHER HIGH HIGHER LOW
    # ====================================

    if len(peaks) >= 2 and len(troughs) >= 2:

        last_high = highs[
            peaks[-1]
        ]

        prev_high = highs[
            peaks[-2]
        ]

        last_low = lows[
            troughs[-1]
        ]

        prev_low = lows[
            troughs[-2]
        ]

        if (
            last_high > prev_high
            and
            last_low > prev_low
        ):

            result[
                "pattern_detected"
            ] = True

            result[
                "pattern_name"
            ] = (
                "Higher High Higher Low"
            )

            result[
                "pattern_type"
            ] = "Bullish"

            result[
                "confidence"
            ] = 75

    # ====================================
    # LOWER HIGH LOWER LOW
    # ====================================

    if len(peaks) >= 2 and len(troughs) >= 2:

        last_high = highs[
            peaks[-1]
        ]

        prev_high = highs[
            peaks[-2]
        ]

        last_low = lows[
            troughs[-1]
        ]

        prev_low = lows[
            troughs[-2]
        ]

        if (
            last_high < prev_high
            and
            last_low < prev_low
        ):

            result[
                "pattern_detected"
            ] = True

            result[
                "pattern_name"
            ] = (
                "Lower High Lower Low"
            )

            result[
                "pattern_type"
            ] = "Bearish"

            result[
                "confidence"
            ] = 75

    return result


# ========================================

# EXECUTE

# ========================================

pattern_5m = detect_patterns(
intraday_5m
)

pattern_15m = detect_patterns(
intraday_15m
)

# ========================================

# PRINT

# ========================================

print(
"\nPATTERN RECOGNITION"
)

print(
json.dumps(
pattern_5m,
indent=4
)
)

print(
json.dumps(
pattern_15m,
indent=4
)
)




# ========================================

# RISK MANAGEMENT ENGINE

# ========================================

def calculate_risk_management():
    result = {}

    # ====================================
    # CURRENT PRICE
    # ====================================

    current_price = (
        intraday_5m_indicators[
            "current_price"
        ]
    )

    atr = (
        intraday_5m_indicators[
            "atr"
        ]
    )

    support = (
        intraday_5m_structure[
            "minor_support"
        ]
    )

    resistance = (
        intraday_5m_structure[
            "minor_resistance"
        ]
    )

    bias = (
        score_result[
            "bias"
        ]
    )

    # ====================================
    # LONG SETUP
    # ====================================

    if bias == "LONG":

        entry = current_price

        stop_loss = max(
            support,
            current_price - atr
        )

        risk = (
            entry -
            stop_loss
        )

        target1 = (
            entry +
            (risk * 1.5)
        )

        target2 = (
            entry +
            (risk * 2)
        )

        target3 = (
            entry +
            (risk * 3)
        )

        reward = (
            target2 -
            entry
        )

        rr_ratio = (
            reward / risk
        ) if risk > 0 else 0

    # ====================================
    # SHORT SETUP
    # ====================================

    elif bias == "SHORT":

        entry = current_price

        stop_loss = min(
            resistance,
            current_price + atr
        )

        risk = (
            stop_loss -
            entry
        )

        target1 = (
            entry -
            (risk * 1.5)
        )

        target2 = (
            entry -
            (risk * 2)
        )

        target3 = (
            entry -
            (risk * 3)
        )

        reward = (
            entry -
            target2
        )

        rr_ratio = (
            reward / risk
        ) if risk > 0 else 0

    else:

        result["trade_setup"] = (
            "NO TRADE"
        )

        return result

    # ====================================
    # POSITION SIZE
    # ====================================

    capital = 100000

    risk_percent = 1

    max_risk_amount = (
        capital *
        risk_percent
    ) / 100

    quantity = (
        max_risk_amount /
        risk
    ) if risk > 0 else 0

    # ====================================
    # OUTPUT
    # ====================================

    result = {

        "trade_setup": bias,

        "entry": round(
            entry,
            2
        ),

        "stop_loss": round(
            stop_loss,
            2
        ),

        "target1": round(
            target1,
            2
        ),

        "target2": round(
            target2,
            2
        ),

        "target3": round(
            target3,
            2
        ),

        "risk_per_share": round(
            risk,
            2
        ),

        "risk_reward_ratio":
        round(
            rr_ratio,
            2
        ),

        "suggested_quantity":
        int(quantity),

        "capital_assumed":
        capital

    }

    return result


# ========================================

# EXECUTE

# ========================================

risk_management = (
calculate_risk_management()
)

# ========================================

# PRINT

# ========================================

print(
"\nRISK MANAGEMENT"
)

print(
json.dumps(
risk_management,
indent=4
)
)
