# Node 1 - Data Engine

# Required packages:

# pip install yfinance pandas numpy



def run_complete_analysis(symbol):
    import yfinance as yf
    import pandas as pd
    import numpy as np
    import json
    # ============================================

    # INPUT

    # ============================================

    # symbol = "TCS.NS"  # Replace with n8n variable later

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

        # # ====================================
        # # VWAP
        # # ====================================
        #
        # typical_price = (
        #     high +
        #     low +
        #     close
        # ) / 3
        #
        # cumulative_tp_volume = (
        #     typical_price *
        #     volume
        # ).cumsum()
        #
        # cumulative_volume = (
        #     volume
        # ).cumsum()
        #
        # vwap = (
        #     cumulative_tp_volume /
        #     cumulative_volume
        # )
        #
        # result["vwap"] = round(
        #     vwap.iloc[-1],
        #     2
        # )
        #
        # result["above_vwap"] = bool(
        #     close.iloc[-1] >
        #     vwap.iloc[-1]
        # )

        # ====================================
        # VWAP (CORRECTED: DAILY SESSION RESET)
        # ====================================

        typical_price = (
                                high +
                                low +
                                close
                        ) / 3

        # Calculate Typical Price * Volume
        tp_volume = typical_price * volume

        # Group by the date portion of the DatetimeIndex to reset daily
        cumulative_tp_volume = (
            tp_volume.groupby(df.index.date).cumsum()
        )

        cumulative_volume = (
            volume.groupby(df.index.date).cumsum()
        )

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

    daily_indicators = calculate_indicators(daily_5y)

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

        # # ====================================
        # # SWING HIGHS
        # # ====================================
        #
        # peak_indexes, _ = find_peaks(
        #     high,
        #     distance=5
        # )
        #
        # swing_highs = high.iloc[peak_indexes]
        #
        # if len(swing_highs) > 0:
        #
        #     result["swing_high"] = round(
        #         float(swing_highs.iloc[-1]),
        #         2
        #     )
        #
        #     result["major_resistance"] = round(
        #         float(swing_highs.max()),
        #         2
        #     )
        #
        #     result["minor_resistance"] = round(
        #         float(swing_highs.iloc[-1]),
        #         2
        #     )
        #
        # else:
        #
        #     result["swing_high"] = None
        #     result["major_resistance"] = None
        #     result["minor_resistance"] = None
        #
        # # ====================================
        # # SWING LOWS
        # # ====================================
        #
        # trough_indexes, _ = find_peaks(
        #     -low,
        #     distance=5
        # )
        #
        # swing_lows = low.iloc[trough_indexes]
        #
        # if len(swing_lows) > 0:
        #
        #     result["swing_low"] = round(
        #         float(swing_lows.iloc[-1]),
        #         2
        #     )
        #
        #     result["major_support"] = round(
        #         float(swing_lows.min()),
        #         2
        #     )
        #
        #     result["minor_support"] = round(
        #         float(swing_lows.iloc[-1]),
        #         2
        #     )
        #
        # else:
        #
        #     result["swing_low"] = None
        #     result["major_support"] = None
        #     result["minor_support"] = None

        # ====================================
        # SWING HIGHS (NO LOOKAHEAD BIAS)
        # ====================================

        # We need 5 bars before and 5 bars after to confirm a peak.
        # So we look at a rolling window of 11 bars (5 + 1 + 5).
        window = 5

        # Calculate the rolling maximum over the last 11 bars
        rolling_max = high.rolling(window=2 * window + 1, center=False).max()

        # The "candidate" peak we are evaluating happened 5 bars ago
        candidate_high = high.shift(window)

        # A peak is officially confirmed today if the candidate from 5 bars ago
        # is equal to the highest high of the entire 11-bar window.
        is_swing_high = (candidate_high == rolling_max)

        # Extract only the confirmed peak values
        confirmed_highs = candidate_high[is_swing_high].dropna()

        if len(confirmed_highs) > 0:

            result["swing_high"] = round(float(confirmed_highs.iloc[-1]), 2)
            result["major_resistance"] = round(float(confirmed_highs.max()), 2)
            result["minor_resistance"] = round(float(confirmed_highs.iloc[-1]), 2)

        else:

            # Professional Fallback: If no distinct swing high is confirmed yet,
            # default to a simple rolling Donchian high.
            result["swing_high"] = None
            result["major_resistance"] = round(float(high.rolling(20).max().iloc[-1]), 2)
            result["minor_resistance"] = round(float(high.rolling(10).max().iloc[-1]), 2)

        # ====================================
        # SWING LOWS (NO LOOKAHEAD BIAS)
        # ====================================

        rolling_min = low.rolling(window=2 * window + 1, center=False).min()

        candidate_low = low.shift(window)

        is_swing_low = (candidate_low == rolling_min)

        confirmed_lows = candidate_low[is_swing_low].dropna()

        if len(confirmed_lows) > 0:

            result["swing_low"] = round(float(confirmed_lows.iloc[-1]), 2)
            result["major_support"] = round(float(confirmed_lows.min()), 2)
            result["minor_support"] = round(float(confirmed_lows.iloc[-1]), 2)

        else:

            # Fallback to rolling Donchian low
            result["swing_low"] = None
            result["major_support"] = round(float(low.rolling(20).min().iloc[-1]), 2)
            result["minor_support"] = round(float(low.rolling(10).min().iloc[-1]), 2)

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

    # # ========================================
    #
    # # PATTERN RECOGNITION ENGINE
    #
    # # ========================================
    #
    # from scipy.signal import find_peaks
    #
    # def detect_patterns(df):
    #     result = {}
    #
    #     close = df["Close"].values
    #
    #     highs = df["High"].values
    #
    #     lows = df["Low"].values
    #
    #     # ====================================
    #     # SWING HIGHS
    #     # ====================================
    #
    #     peaks, _ = find_peaks(
    #         highs,
    #         distance=5
    #     )
    #
    #     # ====================================
    #     # SWING LOWS
    #     # ====================================
    #
    #     troughs, _ = find_peaks(
    #         -lows,
    #         distance=5
    #     )
    #
    #     result["pattern_detected"] = False
    #
    #     result["pattern_name"] = (
    #         "None"
    #     )
    #
    #     result["pattern_type"] = (
    #         "Neutral"
    #     )
    #
    #     result["confidence"] = 0
    #
    #     # ====================================
    #     # DOUBLE TOP
    #     # ====================================
    #
    #     if len(peaks) >= 2:
    #
    #         p1 = highs[peaks[-2]]
    #
    #         p2 = highs[peaks[-1]]
    #
    #         diff = abs(
    #             p1 - p2
    #         ) / p1
    #
    #         if diff < 0.01:
    #
    #             result[
    #                 "pattern_detected"
    #             ] = True
    #
    #             result[
    #                 "pattern_name"
    #             ] = "Double Top"
    #
    #             result[
    #                 "pattern_type"
    #             ] = "Bearish"
    #
    #             result[
    #                 "confidence"
    #             ] = 80
    #
    #     # ====================================
    #     # DOUBLE BOTTOM
    #     # ====================================
    #
    #     if len(troughs) >= 2:
    #
    #         t1 = lows[troughs[-2]]
    #
    #         t2 = lows[troughs[-1]]
    #
    #         diff = abs(
    #             t1 - t2
    #         ) / t1
    #
    #         if diff < 0.01:
    #
    #             result[
    #                 "pattern_detected"
    #             ] = True
    #
    #             result[
    #                 "pattern_name"
    #             ] = "Double Bottom"
    #
    #             result[
    #                 "pattern_type"
    #             ] = "Bullish"
    #
    #             result[
    #                 "confidence"
    #             ] = 80
    #
    #     # ====================================
    #     # HIGHER HIGH HIGHER LOW
    #     # ====================================
    #
    #     if len(peaks) >= 2 and len(troughs) >= 2:
    #
    #         last_high = highs[
    #             peaks[-1]
    #         ]
    #
    #         prev_high = highs[
    #             peaks[-2]
    #         ]
    #
    #         last_low = lows[
    #             troughs[-1]
    #         ]
    #
    #         prev_low = lows[
    #             troughs[-2]
    #         ]
    #
    #         if (
    #             last_high > prev_high
    #             and
    #             last_low > prev_low
    #         ):
    #
    #             result[
    #                 "pattern_detected"
    #             ] = True
    #
    #             result[
    #                 "pattern_name"
    #             ] = (
    #                 "Higher High Higher Low"
    #             )
    #
    #             result[
    #                 "pattern_type"
    #             ] = "Bullish"
    #
    #             result[
    #                 "confidence"
    #             ] = 75
    #
    #     # ====================================
    #     # LOWER HIGH LOWER LOW
    #     # ====================================
    #
    #     if len(peaks) >= 2 and len(troughs) >= 2:
    #
    #         last_high = highs[
    #             peaks[-1]
    #         ]
    #
    #         prev_high = highs[
    #             peaks[-2]
    #         ]
    #
    #         last_low = lows[
    #             troughs[-1]
    #         ]
    #
    #         prev_low = lows[
    #             troughs[-2]
    #         ]
    #
    #         if (
    #             last_high < prev_high
    #             and
    #             last_low < prev_low
    #         ):
    #
    #             result[
    #                 "pattern_detected"
    #             ] = True
    #
    #             result[
    #                 "pattern_name"
    #             ] = (
    #                 "Lower High Lower Low"
    #             )
    #
    #             result[
    #                 "pattern_type"
    #             ] = "Bearish"
    #
    #             result[
    #                 "confidence"
    #             ] = 75
    #
    #     return result
    #
    #


    # ========================================
    # PATTERN RECOGNITION ENGINE (NO LOOKAHEAD)
    # ========================================

    import numpy as np

    def detect_patterns(df):
        result = {}

        highs = df["High"].values
        lows = df["Low"].values

        # ====================================
        # SWING HIGHS (ROLLING WINDOW)
        # ====================================

        window = 5

        rolling_max = df["High"].rolling(window=2 * window + 1, center=False).max()
        candidate_high = df["High"].shift(window)
        is_peak = (candidate_high == rolling_max)

        # Get the integer indices of the confirmed peaks
        peaks = np.where(is_peak)[0]

        # ====================================
        # SWING LOWS (ROLLING WINDOW)
        # ====================================

        rolling_min = df["Low"].rolling(window=2 * window + 1, center=False).min()
        candidate_low = df["Low"].shift(window)
        is_trough = (candidate_low == rolling_min)

        # Get the integer indices of the confirmed troughs
        troughs = np.where(is_trough)[0]

        result["pattern_detected"] = False
        result["pattern_name"] = "None"
        result["pattern_type"] = "Neutral"
        result["confidence"] = 0

        # ====================================
        # DOUBLE TOP
        # ====================================

        if len(peaks) >= 2:

            p1 = highs[peaks[-2]]
            p2 = highs[peaks[-1]]

            diff = abs(p1 - p2) / p1

            if diff < 0.01:
                result["pattern_detected"] = True
                result["pattern_name"] = "Double Top"
                result["pattern_type"] = "Bearish"
                result["confidence"] = 80

        # ====================================
        # DOUBLE BOTTOM
        # ====================================

        if len(troughs) >= 2:

            t1 = lows[troughs[-2]]
            t2 = lows[troughs[-1]]

            diff = abs(t1 - t2) / t1

            if diff < 0.01:
                result["pattern_detected"] = True
                result["pattern_name"] = "Double Bottom"
                result["pattern_type"] = "Bullish"
                result["confidence"] = 80

        # ====================================
        # HIGHER HIGH HIGHER LOW
        # ====================================

        if len(peaks) >= 2 and len(troughs) >= 2:

            last_high = highs[peaks[-1]]
            prev_high = highs[peaks[-2]]

            last_low = lows[troughs[-1]]
            prev_low = lows[troughs[-2]]

            if (last_high > prev_high) and (last_low > prev_low):
                result["pattern_detected"] = True
                result["pattern_name"] = "Higher High Higher Low"
                result["pattern_type"] = "Bullish"
                result["confidence"] = 75

        # ====================================
        # LOWER HIGH LOWER LOW
        # ====================================

        if len(peaks) >= 2 and len(troughs) >= 2:

            last_high = highs[peaks[-1]]
            prev_high = highs[peaks[-2]]

            last_low = lows[troughs[-1]]
            prev_low = lows[troughs[-2]]

            if (last_high < prev_high) and (last_low < prev_low):
                result["pattern_detected"] = True
                result["pattern_name"] = "Lower High Lower Low"
                result["pattern_type"] = "Bearish"
                result["confidence"] = 75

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
    # SECTOR STRENGTH ENGINE
    # ========================================

    import yfinance as yf
    import json

    # ========================================
    # SECTOR MAPPING
    # ========================================

    SECTOR_MAPPING = {

        "Energy": "^CNXENERGY",
        "Power": "^CNXENERGY",

        "Information Technology": "^CNXIT",
        "Technology": "^CNXIT",

        "Financial Services": "^NSEBANK",
        "Banking": "^NSEBANK",

        "Automobile": "^CNXAUTO",
        "Auto": "^CNXAUTO",

        "Pharmaceuticals": "^CNXPHARMA",
        "Healthcare": "^CNXPHARMA",

        "FMCG": "^CNXFMCG",

        "Metals & Mining": "^CNXMETAL",
        "Metal": "^CNXMETAL",

        "Real Estate": "^CNXREALTY",

        "Media": "^CNXMEDIA"
    }

    # ========================================
    # ENGINE
    # ========================================

    def calculate_sector_strength(
        sector,
        daily_1y,
        daily_indicators
    ):

        result = {}

        # ====================================
        # CHECK SECTOR EXISTS
        # ====================================

        sector_index_symbol = (
            SECTOR_MAPPING.get(sector)
        )

        if sector_index_symbol is None:

            return {

                "sector_name": sector,

                "sector_found": False,

                "message":
                "No sector index mapping available"
            }

        # ====================================
        # FETCH SECTOR INDEX
        # ====================================

        sector_index = yf.Ticker(
            sector_index_symbol
        )

        sector_df = sector_index.history(
            period="1y",
            interval="1d",
            auto_adjust=True
        )

        if len(sector_df) < 60:

            return {

                "sector_name": sector,

                "sector_found": False,

                "message":
                "Insufficient sector data"
            }

        # ====================================
        # CLOSE SERIES
        # ====================================

        sector_close = sector_df["Close"]

        # ====================================
        # EMA ANALYSIS
        # ====================================

        sector_20ema = (
            sector_close
            .ewm(span=20)
            .mean()
            .iloc[-1]
        )

        sector_50ema = (
            sector_close
            .ewm(span=50)
            .mean()
            .iloc[-1]
        )

        sector_current = (
            sector_close.iloc[-1]
        )

        # ====================================
        # TREND
        # ====================================

        if (
            sector_current >
            sector_20ema >
            sector_50ema
        ):

            sector_trend = "bullish"

        elif (
            sector_current <
            sector_20ema <
            sector_50ema
        ):

            sector_trend = "bearish"

        else:

            sector_trend = "sideways"

        # ====================================
        # 20 DAY RETURNS
        # ====================================

        stock_return_20d = (
            (
                daily_1y["Close"].iloc[-1]
                -
                daily_1y["Close"].iloc[-20]
            )
            /
            daily_1y["Close"].iloc[-20]
        ) * 100

        sector_return_20d = (
            (
                sector_close.iloc[-1]
                -
                sector_close.iloc[-20]
            )
            /
            sector_close.iloc[-20]
        ) * 100

        # ====================================
        # 50 DAY RETURNS
        # ====================================

        stock_return_50d = (
            (
                daily_1y["Close"].iloc[-1]
                -
                daily_1y["Close"].iloc[-50]
            )
            /
            daily_1y["Close"].iloc[-50]
        ) * 100

        sector_return_50d = (
            (
                sector_close.iloc[-1]
                -
                sector_close.iloc[-50]
            )
            /
            sector_close.iloc[-50]
        ) * 100

        # ====================================
        # RELATIVE STRENGTH
        # ====================================

        relative_strength_20d = (
            stock_return_20d
            -
            sector_return_20d
        )

        relative_strength_50d = (
            stock_return_50d
            -
            sector_return_50d
        )

        # ====================================
        # RS RATING
        # ====================================

        avg_rs = (
            relative_strength_20d
            +
            relative_strength_50d
        ) / 2

        if avg_rs >= 10:

            rs_rating = "very_strong"

        elif avg_rs >= 5:

            rs_rating = "strong"

        elif avg_rs > 0:

            rs_rating = "positive"

        elif avg_rs > -5:

            rs_rating = "neutral"

        else:

            rs_rating = "weak"

        # ====================================
        # LEADERSHIP SCORE
        # ====================================

        leadership_score = 0

        if sector_trend == "bullish":
            leadership_score += 40

        if avg_rs > 0:
            leadership_score += 30

        if (
            daily_indicators[
                "ema_alignment"
            ] == "bullish"
        ):
            leadership_score += 30

        leadership_score = min(
            leadership_score,
            100
        )

        # ====================================
        # LEADER STATUS
        # ====================================

        if leadership_score >= 80:

            leader_status = (
                "sector_leader"
            )

        elif leadership_score >= 60:

            leader_status = (
                "strong_stock"
            )

        elif leadership_score >= 40:

            leader_status = (
                "average_stock"
            )

        else:

            leader_status = (
                "weak_stock"
            )

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "sector_name": sector,

            "sector_index":
            sector_index_symbol,

            "sector_found": True,

            "sector_trend":
            sector_trend,

            "sector_current":
            round(
                sector_current,
                2
            ),

            "sector_20ema":
            round(
                sector_20ema,
                2
            ),

            "sector_50ema":
            round(
                sector_50ema,
                2
            ),

            "stock_return_20d":
            round(
                stock_return_20d,
                2
            ),

            "sector_return_20d":
            round(
                sector_return_20d,
                2
            ),

            "stock_return_50d":
            round(
                stock_return_50d,
                2
            ),

            "sector_return_50d":
            round(
                sector_return_50d,
                2
            ),

            "relative_strength_20d":
            round(
                relative_strength_20d,
                2
            ),

            "relative_strength_50d":
            round(
                relative_strength_50d,
                2
            ),

            "relative_strength_rating":
            rs_rating,

            "leadership_score":
            leadership_score,

            "leader_status":
            leader_status

        }

        return result

    # ========================================
    # EXECUTE
    # ========================================

    sector_strength = (
        calculate_sector_strength(
            sector,
            daily_1y,
            daily_indicators
        )
    )

    # ========================================
    # PRINT
    # ========================================

    print(
        "\nSECTOR STRENGTH ENGINE"
    )

    print(
        json.dumps(
            sector_strength,
            indent=4
        )
    )



    # ========================================
    # RELATIVE STRENGTH VS NIFTY ENGINE
    # ========================================

    import yfinance as yf
    import json

    def calculate_relative_strength_nifty(
        daily_1y
    ):

        result = {}

        # ====================================
        # NIFTY DATA
        # ====================================

        nifty = yf.Ticker("^NSEI")

        nifty_df = nifty.history(
            period="1y",
            interval="1d",
            auto_adjust=True
        )

        if len(nifty_df) < 60:

            return {
                "status": "error",
                "message":
                "Insufficient Nifty data"
            }

        nifty_close = nifty_df["Close"]

        stock_close = (
            daily_1y["Close"]
        )

        # ====================================
        # 20 DAY RETURN
        # ====================================

        stock_return_20d = (
            (
                stock_close.iloc[-1]
                -
                stock_close.iloc[-20]
            )
            /
            stock_close.iloc[-20]
        ) * 100

        nifty_return_20d = (
            (
                nifty_close.iloc[-1]
                -
                nifty_close.iloc[-20]
            )
            /
            nifty_close.iloc[-20]
        ) * 100

        rs_20d = (
            stock_return_20d
            -
            nifty_return_20d
        )

        # ====================================
        # 50 DAY RETURN
        # ====================================

        stock_return_50d = (
            (
                stock_close.iloc[-1]
                -
                stock_close.iloc[-50]
            )
            /
            stock_close.iloc[-50]
        ) * 100

        nifty_return_50d = (
            (
                nifty_close.iloc[-1]
                -
                nifty_close.iloc[-50]
            )
            /
            nifty_close.iloc[-50]
        ) * 100

        rs_50d = (
            stock_return_50d
            -
            nifty_return_50d
        )

        # ====================================
        # 100 DAY RETURN
        # ====================================

        stock_return_100d = (
            (
                stock_close.iloc[-1]
                -
                stock_close.iloc[-100]
            )
            /
            stock_close.iloc[-100]
        ) * 100

        nifty_return_100d = (
            (
                nifty_close.iloc[-1]
                -
                nifty_close.iloc[-100]
            )
            /
            nifty_close.iloc[-100]
        ) * 100

        rs_100d = (
            stock_return_100d
            -
            nifty_return_100d
        )

        # ====================================
        # AVERAGE RS
        # ====================================

        average_rs = (
            rs_20d +
            rs_50d +
            rs_100d
        ) / 3

        # ====================================
        # RS RATING
        # ====================================

        if average_rs >= 15:

            rs_rating = "elite"

            rs_score = 100

        elif average_rs >= 10:

            rs_rating = "very_strong"

            rs_score = 90

        elif average_rs >= 5:

            rs_rating = "strong"

            rs_score = 75

        elif average_rs >= 0:

            rs_rating = "positive"

            rs_score = 60

        elif average_rs >= -5:

            rs_rating = "neutral"

            rs_score = 40

        else:

            rs_rating = "weak"

            rs_score = 20

        # ====================================
        # MARKET LEADER
        # ====================================

        market_leader = bool(
            average_rs > 10
        )

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "stock_return_20d":
            round(
                stock_return_20d,
                2
            ),

            "nifty_return_20d":
            round(
                nifty_return_20d,
                2
            ),

            "relative_strength_20d":
            round(
                rs_20d,
                2
            ),

            "stock_return_50d":
            round(
                stock_return_50d,
                2
            ),

            "nifty_return_50d":
            round(
                nifty_return_50d,
                2
            ),

            "relative_strength_50d":
            round(
                rs_50d,
                2
            ),

            "stock_return_100d":
            round(
                stock_return_100d,
                2
            ),

            "nifty_return_100d":
            round(
                nifty_return_100d,
                2
            ),

            "relative_strength_100d":
            round(
                rs_100d,
                2
            ),

            "average_relative_strength":
            round(
                average_rs,
                2
            ),

            "rs_rating":
            rs_rating,

            "rs_score":
            rs_score,

            "market_leader":
            market_leader

        }

        return result

    # ========================================
    # EXECUTE
    # ========================================

    relative_strength_nifty = (
        calculate_relative_strength_nifty(
            daily_1y
        )
    )

    print(
        "\nRELATIVE STRENGTH VS NIFTY"
    )

    print(
        json.dumps(
            relative_strength_nifty,
            indent=4
        )
    )

    # ========================================
    # TREND REGIME ENGINE
    # ========================================

    import json

    def calculate_trend_regime(df):

        result = {}

        close = df["Close"]
        high = df["High"]
        low = df["Low"]

        # ====================================
        # EMA
        # ====================================

        ema20 = (
            close
            .ewm(span=20)
            .mean()
            .iloc[-1]
        )

        ema50 = (
            close
            .ewm(span=50)
            .mean()
            .iloc[-1]
        )

        current_price = (
            close.iloc[-1]
        )

        # ====================================
        # ADX
        # ====================================

        from ta.trend import ADXIndicator

        adx_indicator = ADXIndicator(
            high=high,
            low=low,
            close=close,
            window=14
        )

        adx = float(
            adx_indicator
            .adx()
            .iloc[-1]
        )

        # ====================================
        # ATR
        # ====================================

        from ta.volatility import AverageTrueRange

        atr_indicator = AverageTrueRange(
            high=high,
            low=low,
            close=close,
            window=14
        )

        atr = float(
            atr_indicator
            .average_true_range()
            .iloc[-1]
        )

        atr_percent = (
            atr /
            current_price
        ) * 100

        # ====================================
        # REGIME DETECTION
        # ====================================

        if (
            current_price > ema20 > ema50
            and
            adx > 25
        ):

            regime = (
                "TRENDING_BULLISH"
            )

        elif (
            current_price < ema20 < ema50
            and
            adx > 25
        ):

            regime = (
                "TRENDING_BEARISH"
            )

        elif (
            adx < 20
        ):

            regime = (
                "SIDEWAYS"
            )

        elif (
            atr_percent > 3
        ):

            regime = (
                "VOLATILE_CHOPPY"
            )

        else:

            regime = (
                "NEUTRAL"
            )

        # ====================================
        # REGIME SCORE
        # ====================================

        if regime == "TRENDING_BULLISH":

            regime_score = 100

        elif regime == "TRENDING_BEARISH":

            regime_score = 90

        elif regime == "NEUTRAL":

            regime_score = 60

        elif regime == "SIDEWAYS":

            regime_score = 40

        else:

            regime_score = 20

        # ====================================
        # STRATEGY SUGGESTION
        # ====================================

        if regime == "TRENDING_BULLISH":

            preferred_strategy = (
                "LONG_BREAKOUT"
            )

        elif regime == "TRENDING_BEARISH":

            preferred_strategy = (
                "SHORT_BREAKDOWN"
            )

        elif regime == "SIDEWAYS":

            preferred_strategy = (
                "RANGE_TRADING"
            )

        elif regime == "VOLATILE_CHOPPY":

            preferred_strategy = (
                "AVOID"
            )

        else:

            preferred_strategy = (
                "WAIT"
            )

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "regime":
            regime,

            "regime_score":
            regime_score,

            "adx":
            round(adx, 2),

            "atr":
            round(atr, 2),

            "atr_percent":
            round(atr_percent, 2),

            "ema20":
            round(ema20, 2),

            "ema50":
            round(ema50, 2),

            "preferred_strategy":
            preferred_strategy

        }

        return result

    # ========================================
    # EXECUTE
    # ========================================

    trend_regime_5m = (
        calculate_trend_regime(
            intraday_5m
        )
    )

    trend_regime_15m = (
        calculate_trend_regime(
            intraday_15m
        )
    )

    trend_regime_hourly = (
        calculate_trend_regime(
            hourly_1h
        )
    )

    print(
        "\nTREND REGIME 5M"
    )

    print(
        json.dumps(
            trend_regime_5m,
            indent=4
        )
    )

    print(
        "\nTREND REGIME 15M"
    )

    print(
        json.dumps(
            trend_regime_15m,
            indent=4
        )
    )

    print(
        "\nTREND REGIME HOURLY"
    )

    print(
        json.dumps(
            trend_regime_hourly,
            indent=4
        )
    )


    # ========================================
    # MULTI TIMEFRAME ALIGNMENT ENGINE
    # ========================================

    def calculate_timeframe_alignment():

        result = {}

        # ====================================
        # DAILY TREND
        # ====================================

        daily_trend = (
            daily_indicators[
                "ema_alignment"
            ]
        )

        # ====================================
        # HOURLY TREND
        # ====================================

        hourly_trend = (
            hourly_indicators[
                "ema_alignment"
            ]
        )

        # ====================================
        # 15M TREND
        # ====================================

        trend_15m = (
            intraday_15m_indicators[
                "ema_alignment"
            ]
        )

        # ====================================
        # 5M TREND
        # ====================================

        trend_5m = (
            intraday_5m_indicators[
                "ema_alignment"
            ]
        )

        bullish_count = 0
        bearish_count = 0

        trends = [
            daily_trend,
            hourly_trend,
            trend_15m,
            trend_5m
        ]

        for trend in trends:

            if trend == "bullish":

                bullish_count += 1

            elif trend == "bearish":

                bearish_count += 1

        # ====================================
        # ALIGNMENT LOGIC
        # ====================================

        if bullish_count == 4:

            alignment = (
                "FULL_BULLISH"
            )

            alignment_score = 100

        elif bullish_count >= 3:

            alignment = (
                "STRONG_BULLISH"
            )

            alignment_score = 80

        elif bearish_count == 4:

            alignment = (
                "FULL_BEARISH"
            )

            alignment_score = 100

        elif bearish_count >= 3:

            alignment = (
                "STRONG_BEARISH"
            )

            alignment_score = 80

        elif bullish_count == bearish_count:

            alignment = (
                "MIXED"
            )

            alignment_score = 40

        else:

            alignment = (
                "PARTIAL"
            )

            alignment_score = 60

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "daily_trend":
            daily_trend,

            "hourly_trend":
            hourly_trend,

            "trend_15m":
            trend_15m,

            "trend_5m":
            trend_5m,

            "bullish_count":
            bullish_count,

            "bearish_count":
            bearish_count,

            "alignment":
            alignment,

            "alignment_score":
            alignment_score

        }

        return result

    # ========================================
    # EXECUTE
    # ========================================

    timeframe_alignment = (
        calculate_timeframe_alignment()
    )

    print(
        "\nMULTI TIMEFRAME ALIGNMENT"
    )

    print(
        json.dumps(
            timeframe_alignment,
            indent=4
        )
    )

    # ========================================
    # TRADE SETUP ENGINE
    # ========================================

    def calculate_trade_setup():

        result = {}

        setup = "NO_SETUP"
        quality = "LOW"
        confidence = 0

        breakout = (
            intraday_5m_structure[
                "breakout_status"
            ]
        )

        trend = (
            trend_regime_5m[
                "regime"
            ]
        )

        alignment = (
            timeframe_alignment[
                "alignment"
            ]
        )

        rs_rating = (
            relative_strength_nifty[
                "rs_rating"
            ]
        )

        market_sentiment = (
            market_context[
                "market_sentiment"
            ]
        )

        current_price = (
            intraday_5m_indicators[
                "current_price"
            ]
        )

        ema20 = (
            intraday_5m_indicators[
                "ema20"
            ]
        )

        # ====================================
        # BREAKOUT LONG
        # ====================================

        if (

            breakout == "bullish_breakout"

            and

            trend == "TRENDING_BULLISH"

            and

            alignment in [
                "FULL_BULLISH",
                "STRONG_BULLISH"
            ]

            and

            rs_rating in [
                "elite",
                "very_strong",
                "strong"
            ]

        ):

            setup = "BREAKOUT_LONG"

            confidence = 95

            quality = "A+"

        # ====================================
        # PULLBACK LONG
        # ====================================

        elif (

            current_price > ema20

            and

            trend == "TRENDING_BULLISH"

            and

            alignment in [
                "FULL_BULLISH",
                "STRONG_BULLISH"
            ]

            and

            breakout == "inside_range"

        ):

            setup = "PULLBACK_LONG"

            confidence = 85

            quality = "A"

        # ====================================
        # TREND CONTINUATION LONG
        # ====================================

        elif (

            trend == "TRENDING_BULLISH"

            and

            rs_rating in [
                "elite",
                "very_strong"
            ]

            and

            market_sentiment == "strong_bullish"

        ):

            setup = (
                "TREND_CONTINUATION_LONG"
            )

            confidence = 80

            quality = "A"

        # ====================================
        # BREAKDOWN SHORT
        # ====================================

        elif (

            breakout == "bearish_breakdown"

            and

            trend == "TRENDING_BEARISH"

            and

            alignment in [
                "FULL_BEARISH",
                "STRONG_BEARISH"
            ]

        ):

            setup = (
                "BREAKDOWN_SHORT"
            )

            confidence = 95

            quality = "A+"

        # ====================================
        # PULLBACK SHORT
        # ====================================

        elif (

            current_price < ema20

            and

            trend == "TRENDING_BEARISH"

            and

            alignment in [
                "FULL_BEARISH",
                "STRONG_BEARISH"
            ]

        ):

            setup = (
                "PULLBACK_SHORT"
            )

            confidence = 85

            quality = "A"

        # ====================================
        # TREND CONTINUATION SHORT
        # ====================================

        elif (

            trend == "TRENDING_BEARISH"

            and

            market_sentiment == "bearish"

        ):

            setup = (
                "TREND_CONTINUATION_SHORT"
            )

            confidence = 80

            quality = "A"

        # ====================================
        # NO SETUP
        # ====================================

        else:

            setup = "NO_SETUP"

            confidence = 40

            quality = "LOW"

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "setup": setup,

            "quality": quality,

            "confidence": confidence,

            "trend_regime":
            trend,

            "alignment":
            alignment,

            "market_sentiment":
            market_sentiment,

            "relative_strength":
            rs_rating

        }

        return result


    # ========================================
    # EXECUTE
    # ========================================

    trade_setup = (
        calculate_trade_setup()
    )

    print(
        "\nTRADE SETUP ENGINE"
    )

    print(
        json.dumps(
            trade_setup,
            indent=4
        )
    )

    # ========================================
    # CANDLESTICK ENGINE
    # ========================================

    def calculate_candlestick_patterns(df):

        result = {}

        if len(df) < 3:

            return {
                "pattern_detected": False
            }

        # ====================================
        # LAST 3 CANDLES
        # ====================================

        c1 = df.iloc[-3]
        c2 = df.iloc[-2]
        c3 = df.iloc[-1]

        pattern = "None"
        signal = "Neutral"
        confidence = 0

        # ====================================
        # BODY SIZE
        # ====================================

        body1 = abs(
            c1["Close"] - c1["Open"]
        )

        body2 = abs(
            c2["Close"] - c2["Open"]
        )

        body3 = abs(
            c3["Close"] - c3["Open"]
        )

        # ====================================
        # BULLISH ENGULFING
        # ====================================

        if (

            c2["Close"] < c2["Open"]

            and

            c3["Close"] > c3["Open"]

            and

            c3["Open"] < c2["Close"]

            and

            c3["Close"] > c2["Open"]

        ):

            pattern = "Bullish Engulfing"

            signal = "Bullish"

            confidence = 90

        # ====================================
        # BEARISH ENGULFING
        # ====================================

        elif (

            c2["Close"] > c2["Open"]

            and

            c3["Close"] < c3["Open"]

            and

            c3["Open"] > c2["Close"]

            and

            c3["Close"] < c2["Open"]

        ):

            pattern = "Bearish Engulfing"

            signal = "Bearish"

            confidence = 90

        # ====================================
        # HAMMER
        # ====================================

        elif (

            body3 > 0

            and

            (
                min(
                    c3["Open"],
                    c3["Close"]
                )
                -
                c3["Low"]
            )

            > (body3 * 2)

        ):

            pattern = "Hammer"

            signal = "Bullish"

            confidence = 75

        # ====================================
        # SHOOTING STAR
        # ====================================

        elif (

            body3 > 0

            and

            (
                c3["High"]
                -
                max(
                    c3["Open"],
                    c3["Close"]
                )
            )

            > (body3 * 2)

        ):

            pattern = "Shooting Star"

            signal = "Bearish"

            confidence = 75

        # ====================================
        # MORNING STAR
        # ====================================

        elif (

            c1["Close"] < c1["Open"]

            and

            body2 < body1 * 0.5

            and

            c3["Close"] > c3["Open"]

        ):

            pattern = "Morning Star"

            signal = "Bullish"

            confidence = 85

        # ====================================
        # EVENING STAR
        # ====================================

        elif (

            c1["Close"] > c1["Open"]

            and

            body2 < body1 * 0.5

            and

            c3["Close"] < c3["Open"]

        ):

            pattern = "Evening Star"

            signal = "Bearish"

            confidence = 85

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "pattern_detected":
            pattern != "None",

            "candlestick_pattern":
            pattern,

            "signal":
            signal,

            "confidence":
            confidence

        }

        return result


    # ========================================
    # EXECUTE
    # ========================================

    candlestick_5m = (
        calculate_candlestick_patterns(
            intraday_5m
        )
    )

    candlestick_15m = (
        calculate_candlestick_patterns(
            intraday_15m
        )
    )

    print(
        "\nCANDLESTICK 5M"
    )

    print(
        json.dumps(
            candlestick_5m,
            indent=4
        )
    )

    print(
        "\nCANDLESTICK 15M"
    )

    print(
        json.dumps(
            candlestick_15m,
            indent=4
        )
    )

    # ========================================
    # VOLATILITY REGIME ENGINE
    # ========================================

    from ta.volatility import AverageTrueRange
    import json

    def calculate_volatility_regime(df):

        result = {}

        close = df["Close"]
        high = df["High"]
        low = df["Low"]

        current_price = float(
            close.iloc[-1]
        )

        # ====================================
        # ATR
        # ====================================

        atr_indicator = AverageTrueRange(
            high=high,
            low=low,
            close=close,
            window=14
        )

        atr = float(
            atr_indicator
            .average_true_range()
            .iloc[-1]
        )

        # ====================================
        # ATR %
        # ====================================

        atr_percent = (
            atr /
            current_price
        ) * 100

        # ====================================
        # HISTORICAL ATR %
        # ====================================

        atr_series = (
            AverageTrueRange(
                high=high,
                low=low,
                close=close,
                window=14
            )
            .average_true_range()
        )

        atr_percent_series = (
            atr_series /
            close
        ) * 100

        historical_avg = float(
            atr_percent_series
            .tail(100)
            .mean()
        )

        volatility_ratio = (
            atr_percent /
            historical_avg
        )

        # ====================================
        # VOLATILITY REGIME
        # ====================================

        if volatility_ratio < 0.75:

            volatility_regime = (
                "LOW_VOLATILITY"
            )

            volatility_score = 40

        elif volatility_ratio < 1.25:

            volatility_regime = (
                "NORMAL_VOLATILITY"
            )

            volatility_score = 80

        elif volatility_ratio < 2:

            volatility_regime = (
                "HIGH_VOLATILITY"
            )

            volatility_score = 60

        else:

            volatility_regime = (
                "EXTREME_VOLATILITY"
            )

            volatility_score = 20

        # ====================================
        # POSITION SIZE FACTOR
        # ====================================

        if volatility_regime == "LOW_VOLATILITY":

            position_size_factor = 1.2

        elif volatility_regime == "NORMAL_VOLATILITY":

            position_size_factor = 1.0

        elif volatility_regime == "HIGH_VOLATILITY":

            position_size_factor = 0.75

        else:

            position_size_factor = 0.5

        # ====================================
        # OUTPUT
        # ====================================

        result = {

            "atr":
            round(atr, 2),

            "atr_percent":
            round(
                atr_percent,
                2
            ),

            "historical_avg_atr_percent":
            round(
                historical_avg,
                2
            ),

            "volatility_ratio":
            round(
                volatility_ratio,
                2
            ),

            "volatility_regime":
            volatility_regime,

            "volatility_score":
            volatility_score,

            "position_size_factor":
            position_size_factor

        }

        return result


    # ========================================
    # EXECUTE
    # ========================================

    volatility_regime_5m = (
        calculate_volatility_regime(
            intraday_5m
        )
    )

    volatility_regime_15m = (
        calculate_volatility_regime(
            intraday_15m
        )
    )

    volatility_regime_hourly = (
        calculate_volatility_regime(
            hourly_1h
        )
    )

    print(
        "\nVOLATILITY REGIME 5M"
    )

    print(
        json.dumps(
            volatility_regime_5m,
            indent=4
        )
    )

    print(
        "\nVOLATILITY REGIME 15M"
    )

    print(
        json.dumps(
            volatility_regime_15m,
            indent=4
        )
    )

    print(
        "\nVOLATILITY REGIME HOURLY"
    )

    print(
        json.dumps(
            volatility_regime_hourly,
            indent=4
        )
    )

    # # ========================================
    # # INTELLIGENT SCORING ENGINE
    # # ========================================
    #
    # def calculate_score():
    #
    #     reasons = []
    #
    #     trend_score = 0
    #     momentum_score = 0
    #     structure_score = 0
    #     strength_score = 0
    #     quality_score = 0
    #
    #     # ====================================
    #     # TREND SCORE
    #     # ====================================
    #
    #     if daily_indicators["ema_alignment"] == "bullish":
    #         trend_score += 30
    #
    #     if trend_regime_5m["regime"] == "TRENDING_BULLISH":
    #         trend_score += 30
    #
    #     if timeframe_alignment["alignment"] in [
    #         "FULL_BULLISH",
    #         "STRONG_BULLISH"
    #     ]:
    #         trend_score += 40
    #
    #     trend_score = min(100, trend_score)
    #
    #     # ====================================
    #     # MOMENTUM SCORE
    #     # ====================================
    #
    #     if 50 <= daily_indicators["rsi"] <= 70:
    #         momentum_score += 30
    #
    #     if daily_indicators["macd_signal"] == "bullish":
    #         momentum_score += 35
    #
    #     if daily_indicators["adx"] > 25:
    #         momentum_score += 35
    #
    #     momentum_score = min(100, momentum_score)
    #
    #     # ====================================
    #     # STRUCTURE SCORE
    #     # ====================================
    #
    #     if pattern_5m["pattern_type"] == "Bullish":
    #         structure_score += 30
    #
    #     if candlestick_5m["signal"] == "Bullish":
    #         structure_score += 30
    #
    #     if trade_setup["setup"] != "NO_SETUP":
    #         structure_score += 40
    #
    #     structure_score = min(100, structure_score)
    #
    #     # ====================================
    #     # STRENGTH SCORE
    #     # ====================================
    #
    #     if sector_strength["leader_status"] == "sector_leader":
    #         strength_score += 40
    #
    #     elif sector_strength["leader_status"] == "strong_stock":
    #         strength_score += 25
    #
    #     if relative_strength_nifty["rs_rating"] == "elite":
    #         strength_score += 35
    #
    #     elif relative_strength_nifty["rs_rating"] == "very_strong":
    #         strength_score += 25
    #
    #     elif relative_strength_nifty["rs_rating"] == "strong":
    #         strength_score += 15
    #
    #     if market_context["market_sentiment"] in [
    #         "bullish",
    #         "strong_bullish"
    #     ]:
    #         strength_score += 25
    #
    #     strength_score = min(100, strength_score)
    #
    #     # ====================================
    #     # QUALITY SCORE
    #     # ====================================
    #
    #     if trade_setup["quality"] == "A+":
    #         quality_score += 40
    #
    #     elif trade_setup["quality"] == "A":
    #         quality_score += 30
    #
    #     if volatility_regime_5m["volatility_regime"] == "NORMAL_VOLATILITY":
    #         quality_score += 30
    #
    #     if daily_volume["volume_signal"] == "high_volume":
    #         quality_score += 30
    #
    #     quality_score = min(100, quality_score)
    #
    #     # ====================================
    #     # OVERALL SCORE
    #     # ====================================
    #
    #     final_score = round(
    #
    #         trend_score * 0.25 +
    #
    #         momentum_score * 0.20 +
    #
    #         structure_score * 0.20 +
    #
    #         strength_score * 0.20 +
    #
    #         quality_score * 0.15,
    #
    #         2
    #
    #     )
    #
    #     # ====================================
    #     # REASONS
    #     # ====================================
    #
    #     reasons.extend([
    #
    #         f"Trend Score: {trend_score}",
    #
    #         f"Momentum Score: {momentum_score}",
    #
    #         f"Structure Score: {structure_score}",
    #
    #         f"Strength Score: {strength_score}",
    #
    #         f"Quality Score: {quality_score}"
    #
    #     ])
    #
    #     return {
    #
    #         "overall_score": final_score,
    #
    #         "trend_score": trend_score,
    #
    #         "momentum_score": momentum_score,
    #
    #         "structure_score": structure_score,
    #
    #         "strength_score": strength_score,
    #
    #         "quality_score": quality_score,
    #
    #         "trade_setup": trade_setup["setup"],
    #
    #         "trade_quality": trade_setup["quality"],
    #
    #         "reasons": reasons
    #
    #     }

    # # ========================================
    #
    # # SCORING ENGINE
    #
    # # ========================================
    #
    # def calculate_score():
    #
    #
    #     score = 0
    #
    #     reasons = []
    #
    #     # ====================================
    #     # 5M TREND
    #     # ====================================
    #
    #     if intraday_5m_indicators["ema_alignment"] == "bullish":
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Bullish EMA alignment on 5M"
    #         )
    #
    #     elif intraday_5m_indicators["ema_alignment"] == "bearish":
    #
    #         score -= 10
    #
    #         reasons.append(
    #             "Bearish EMA alignment on 5M"
    #         )
    #
    #     # ====================================
    #     # RSI
    #     # ====================================
    #
    #     rsi = intraday_5m_indicators["rsi14"]
    #
    #     if rsi > 60:
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Strong RSI momentum"
    #         )
    #
    #     elif rsi < 40:
    #
    #         score -= 10
    #
    #         reasons.append(
    #             "Weak RSI momentum"
    #         )
    #
    #     # ====================================
    #     # MACD
    #     # ====================================
    #
    #     if (
    #         intraday_5m_indicators["macd"]
    #         >
    #         intraday_5m_indicators[
    #             "macd_signal"
    #         ]
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Bullish MACD crossover"
    #         )
    #
    #     else:
    #
    #         score -= 5
    #
    #     # ====================================
    #     # ADX
    #     # ====================================
    #
    #     if (
    #         intraday_5m_indicators["adx"]
    #         > 25
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Strong trend strength"
    #         )
    #
    #     # ====================================
    #     # VWAP
    #     # ====================================
    #
    #     if (
    #         intraday_5m_indicators[
    #             "above_vwap"
    #         ]
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Price above VWAP"
    #         )
    #
    #     # ====================================
    #     # VOLUME
    #     # ====================================
    #
    #     if (
    #         intraday_5m_volume[
    #             "volume_spike"
    #         ]
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Volume spike detected"
    #         )
    #
    #     if (
    #         intraday_5m_volume[
    #             "volume_confirmation"
    #         ]
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Volume confirms move"
    #         )
    #
    #     # ====================================
    #     # MARKET STRUCTURE
    #     # ====================================
    #
    #     breakout = (
    #         intraday_5m_structure[
    #             "breakout_status"
    #         ]
    #     )
    #
    #     if breakout == "bullish_breakout":
    #
    #         score += 15
    #
    #         reasons.append(
    #             "Bullish breakout"
    #         )
    #
    #     elif breakout == "bearish_breakdown":
    #
    #         score -= 15
    #
    #         reasons.append(
    #             "Bearish breakdown"
    #         )
    #
    #     # ====================================
    #     # MARKET CONTEXT
    #     # ====================================
    #
    #     sentiment = (
    #         market_context[
    #             "market_sentiment"
    #         ]
    #     )
    #
    #     if sentiment == "strong_bullish":
    #
    #         score += 15
    #
    #         reasons.append(
    #             "Bullish market"
    #         )
    #
    #     elif sentiment == "bearish":
    #
    #         score -= 15
    #
    #         reasons.append(
    #             "Weak market"
    #         )
    #
    #
    #     if relative_strength_nifty["rs_rating"] == "elite":
    #
    #         score += 20
    #
    #         reasons.append(
    #             "Elite market leader"
    #         )
    #
    #     elif relative_strength_nifty["rs_rating"] == "very_strong":
    #
    #         score += 15
    #
    #         reasons.append(
    #             "Strong outperformance vs Nifty"
    #         )
    #
    #     elif relative_strength_nifty["rs_rating"] == "strong":
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Outperforming Nifty"
    #         )
    #
    #     elif relative_strength_nifty["rs_rating"] == "weak":
    #
    #         score -= 10
    #
    #         reasons.append(
    #             "Underperforming Nifty"
    #         )
    #
    #     # ====================================
    #     # TREND REGIME
    #     # ====================================
    #
    #     if trend_regime_5m["regime"] == "TRENDING_BULLISH":
    #
    #         score += 15
    #         reasons.append("Bullish trend regime")
    #
    #     elif trend_regime_5m["regime"] == "TRENDING_BEARISH":
    #
    #         score -= 15
    #         reasons.append("Bearish trend regime")
    #
    #     elif trend_regime_5m["regime"] == "SIDEWAYS":
    #
    #         score -= 10
    #         reasons.append("Sideways market")
    #
    #     elif trend_regime_5m["regime"] == "VOLATILE_CHOPPY":
    #
    #         score -= 20
    #         reasons.append("Choppy market")
    #     if sector_strength["leader_status"] == "sector_leader":
    #
    #         score += 15
    #         reasons.append("Sector leader")
    #
    #     elif sector_strength["leader_status"] == "strong_stock":
    #
    #         score += 10
    #         reasons.append("Strong sector stock")
    #
    #     elif sector_strength["leader_status"] == "weak_stock":
    #
    #         score -= 10
    #         reasons.append("Weak sector stock")
    #
    #     if pattern_5m["pattern_type"] == "Bullish":
    #
    #         score += 10
    #         reasons.append("Bullish chart pattern")
    #
    #     elif pattern_5m["pattern_type"] == "Bearish":
    #
    #         score -= 10
    #         reasons.append("Bullish chart pattern")
    #
    #     # ====================================
    #     # MULTI TIMEFRAME ALIGNMENT
    #     # ====================================
    #
    #     if (
    #             timeframe_alignment[
    #                 "alignment"
    #             ] == "FULL_BULLISH"
    #     ):
    #
    #         score += 20
    #
    #         reasons.append(
    #             "All timeframes bullish"
    #         )
    #
    #     elif (
    #             timeframe_alignment[
    #                 "alignment"
    #             ] == "STRONG_BULLISH"
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Strong bullish alignment"
    #         )
    #
    #     elif (
    #             timeframe_alignment[
    #                 "alignment"
    #             ] == "FULL_BEARISH"
    #     ):
    #
    #         score -= 20
    #
    #         reasons.append(
    #             "All timeframes bearish"
    #         )
    #
    #     elif (
    #             timeframe_alignment[
    #                 "alignment"
    #             ] == "STRONG_BEARISH"
    #     ):
    #
    #         score -= 10
    #
    #         reasons.append(
    #             "Strong bearish alignment"
    #         )
    #
    #     elif (
    #             timeframe_alignment[
    #                 "alignment"
    #             ] == "MIXED"
    #     ):
    #
    #         score -= 5
    #
    #         reasons.append(
    #             "Mixed timeframe signals"
    #         )
    #
    #     # ====================================
    #     # TRADE SETUP
    #     # ====================================
    #
    #     if trade_setup["quality"] == "A+":
    #
    #         score += 20
    #
    #         reasons.append(
    #             f"{trade_setup['setup']} detected"
    #         )
    #
    #     elif trade_setup["quality"] == "A":
    #
    #         score += 10
    #
    #         reasons.append(
    #             f"{trade_setup['setup']} detected"
    #         )
    #
    #     elif trade_setup["setup"] == "NO_SETUP":
    #
    #         score -= 10
    #
    #         reasons.append(
    #             "No clear trade setup"
    #         )
    #
    #     # ====================================
    #     # CANDLESTICK PATTERN
    #     # ====================================
    #
    #     if (
    #             candlestick_5m["signal"]
    #             ==
    #             "Bullish"
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             candlestick_5m[
    #                 "candlestick_pattern"
    #             ]
    #         )
    #
    #     elif (
    #             candlestick_5m["signal"]
    #             ==
    #             "Bearish"
    #     ):
    #
    #         score -= 10
    #
    #         reasons.append(
    #             candlestick_5m[
    #                 "candlestick_pattern"
    #             ]
    #         )
    #
    #     # ====================================
    #     # VOLATILITY REGIME
    #     # ====================================
    #
    #     if (
    #             volatility_regime_5m[
    #                 "volatility_regime"
    #             ]
    #             ==
    #             "NORMAL_VOLATILITY"
    #     ):
    #
    #         score += 10
    #
    #         reasons.append(
    #             "Healthy volatility"
    #         )
    #
    #     elif (
    #             volatility_regime_5m[
    #                 "volatility_regime"
    #             ]
    #             ==
    #             "LOW_VOLATILITY"
    #     ):
    #
    #         score -= 5
    #
    #         reasons.append(
    #             "Low volatility"
    #         )
    #
    #     elif (
    #             volatility_regime_5m[
    #                 "volatility_regime"
    #             ]
    #             ==
    #             "HIGH_VOLATILITY"
    #     ):
    #
    #         score -= 5
    #
    #         reasons.append(
    #             "High volatility"
    #         )
    #
    #     elif (
    #             volatility_regime_5m[
    #                 "volatility_regime"
    #             ]
    #             ==
    #             "EXTREME_VOLATILITY"
    #     ):
    #
    #         score -= 15
    #
    #         reasons.append(
    #             "Extreme volatility"
    #         )
    #
    #
    #     # ====================================
    #     # NORMALIZE
    #     # ====================================
    #
    #     score = max(0, min(100, score))
    #
    #     # ====================================
    #     # BIAS
    #     # ====================================
    #
    #     if score >= 75:
    #
    #         bias = "LONG"
    #
    #     elif score <= 30:
    #
    #         bias = "SHORT"
    #
    #     else:
    #
    #         bias = "WAIT"
    #
    #     confidence = score
    #
    #     return {
    #         "score": score,
    #         "bias": bias,
    #         "confidence": confidence,
    #         "reasons": reasons
    #     }

    # score_result = calculate_score()
    #
    # print("\nSCORING ENGINE")
    #
    # print(
    # json.dumps(
    # score_result,
    # indent=4
    # )
    # )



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

        setup = trade_setup["setup"]

        if "LONG" in setup:
            bias = "LONG"

        elif "SHORT" in setup:
            bias = "SHORT"

        else:
            bias = "WAIT"

        # ====================================
        # LONG SETUP
        # ====================================

        if bias == "LONG":

            entry = current_price

            if support is not None:

                stop_loss = min(
                    support,
                    current_price - atr
                )

            else:

                stop_loss = (
                        current_price - atr
                )

            # Safety check

            if stop_loss >= entry:
                stop_loss = (
                        current_price - atr
                )

            risk = entry - stop_loss

            target1 = (
                    entry +
                    risk * 1.5
            )

            target2 = (
                    entry +
                    risk * 2
            )

            target3 = (
                    entry +
                    risk * 3
            )

            reward = target2 - entry

            rr_ratio = (
                    reward / risk
            ) if risk > 0 else 0

        # ====================================
        # SHORT SETUP
        # ====================================

        elif bias == "SHORT":

            entry = current_price

            if resistance is not None:

                stop_loss = max(

                    resistance,

                    current_price + atr

                )


            else:

                stop_loss = (

                        current_price + atr

                )

            # Safety check

            if stop_loss <= entry:
                stop_loss = (

                        current_price + atr

                )

            risk = stop_loss - entry

            target1 = (

                    entry -

                    risk * 1.5

            )

            target2 = (

                    entry -

                    risk * 2

            )

            target3 = (

                    entry -

                    risk * 3

            )

            reward = entry - target2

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


    # ========================================
    # NEWS COLLECTION ENGINE
    # ========================================

    import requests
    import json
    from datetime import datetime


    def collect_news(
            stock_name,
            api_key,
            max_articles=15
    ):

        news_result = {}

        try:

            url = (
                "https://newsapi.org/v2/everything"
            )

            params = {

                "q": symbol + "stock",

                "language": "en",

                "sortBy": "publishedAt",

                "pageSize": max_articles,

                "apiKey": api_key

            }

            response = requests.get(
                url,
                params=params,
                timeout=20
            )

            data = response.json()

            articles = []

            if "articles" in data:

                for article in data["articles"]:

                    articles.append({

                        "headline":
                        article.get(
                            "title",
                            ""
                        ),

                        "description":
                        article.get(
                            "description",
                            ""
                        ),

                        "source":
                        article.get(
                            "source",
                            {}
                        ).get(
                            "name",
                            ""
                        ),

                        "published":
                        article.get(
                            "publishedAt",
                            ""
                        ),

                        "url":
                        article.get(
                            "url",
                            ""
                        )

                    })

            news_result = {

                "stock":
                stock_name,

                "news_count":
                len(articles),

                "collection_time":
                datetime.now().strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),

                "articles":
                articles

            }

        except Exception as e:

            news_result = {

                "stock":
                stock_name,

                "error":
                str(e),

                "articles":
                []

            }

        return news_result


    # ========================================
    # EXECUTE
    # ========================================

    news_data = collect_news(

        stock_name=symbol,

        api_key="58f358a33e734e49929b729fdc8131ae",

        max_articles=15

    )

    print(
        "\nNEWS COLLECTION ENGINE"
    )

    # print(
    #     json.dumps(
    #         news_data,
    #         indent=4
    #     )
    # )


    # ========================================
    # MASTER ANALYSIS JSON
    # ========================================

    master_analysis = {

        # ====================================
        # BASIC INFO
        # ====================================

        "symbol": symbol,

        "company_name": company_name,

        "generated_at": pd.Timestamp.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        # ====================================
        # DATA ENGINE
        # ====================================

        "stock_info": output["stock_info"],

        "dataset_info": output["dataset_info"],

        # ====================================
        # INDICATOR ENGINE
        # ====================================

        "daily_indicators":
        daily_indicators,

        "hourly_indicators":
        hourly_indicators,

        "intraday_15m_indicators":
        intraday_15m_indicators,

        "intraday_5m_indicators":
        intraday_5m_indicators,

        # ====================================
        # MARKET STRUCTURE ENGINE
        # ====================================

        "daily_structure":
        daily_structure,

        "hourly_structure":
        hourly_structure,

        "intraday_15m_structure":
        intraday_15m_structure,

        "intraday_5m_structure":
        intraday_5m_structure,

        # ====================================
        # VOLUME ENGINE
        # ====================================

        "daily_volume":
        daily_volume,

        "hourly_volume":
        hourly_volume,

        "intraday_15m_volume":
        intraday_15m_volume,

        "intraday_5m_volume":
        intraday_5m_volume,

        # ====================================
        # MARKET CONTEXT ENGINE
        # ====================================

        "market_context":
        market_context,

        # ====================================
        # PATTERN ENGINE
        # ====================================

        "pattern_5m":
        pattern_5m,

        "pattern_15m":
        pattern_15m,

        # ====================================
        # SECTOR STRENGTH ENGINE
        # ====================================

        "sector_strength":
        sector_strength,

        # ====================================
        # RELATIVE STRENGTH ENGINE
        # ====================================

        "relative_strength_nifty":
        relative_strength_nifty,

        # ====================================
        # TREND REGIME ENGINE
        # ====================================

        "trend_regime_5m":
        trend_regime_5m,

        "trend_regime_15m":
        trend_regime_15m,

        "trend_regime_hourly":
        trend_regime_hourly,

        # ====================================
        # MULTI TIMEFRAME ALIGNMENT ENGINE
        # ====================================

        "timeframe_alignment":
        timeframe_alignment,

        # ====================================
        # TRADE SETUP ENGINE
        # ====================================

        "trade_setup":
        trade_setup,

        # ====================================
        # CANDLESTICK ENGINE
        # ====================================

        "candlestick_5m":
        candlestick_5m,

        "candlestick_15m":
        candlestick_15m,

        # ====================================
        # VOLATILITY ENGINE
        # ====================================

        "volatility_regime_5m":
        volatility_regime_5m,

        "volatility_regime_15m":
        volatility_regime_15m,

        "volatility_regime_hourly":
        volatility_regime_hourly,

        # ====================================
        # RISK MANAGEMENT ENGINE
        # ====================================

        "risk_management":
        risk_management

    }

    # ========================================
    # FINAL OUTPUT
    # ========================================

    print(
        "\nMASTER ANALYSIS JSON"
    )

    print(
        json.dumps(
            master_analysis,
            indent=4,
            default=str
        )
    )
    return  master_analysis

# run_complete_analysis("TCS.NS")