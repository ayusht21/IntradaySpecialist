from IntradayCalculations import run_complete_analysis
list = ["TCS.NS" ,"JSWSTEEL.NS", "RECLTD.NS","JUBLFOOD.NS"]
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv(override=True)
chatgpt = OpenAI()

for i in list:
    analysis = run_complete_analysis(i)
    messages = messages = [
        {"role": "system",
         "content": f"""You are a trading decision AI.

Analyze ONLY the supplied MASTER ANALYSIS JSON. Do not use external knowledge, news, assumptions, or data that is not provided.

Your job is to predict the **most likely next price direction**:

- LONG
- SHORT
- WAIT

Prioritize:
1. 5M momentum/structure
2. 15M confirmation
3. 1H trend
4. Daily trend
5. Volume, VWAP, RSI, MACD, EMA, patterns, support/resistance, sector and market context

Resolve conflicting signals and choose the side with the stronger probability. Do not be overly conservative. Use WAIT only when evidence is genuinely balanced.

For LONG/SHORT, provide technically reasonable entry, stop loss and targets using only supplied levels and ATR.

Return ONLY:

DECISION: LONG / SHORT / WAIT
CONFIDENCE: XX%
CURRENT PRICE: ₹XXXX
ENTRY: ₹XXXX–₹XXXX
STOP LOSS: ₹XXXX
TARGET 1: ₹XXXX
TARGET 2: ₹XXXX
RISK/REWARD: X:X
WHY: 2–4 short bullet points
INVALIDATION: One short sentence
FINAL VIEW: One sentence predicting the most likely direction

Confidence should reflect the strength and agreement of the evidence. Do not artificially increase confidence."""},
        {"role": "user", "content":f"{analysis}"}
    ]
    response = chatgpt.chat.completions.create(model="gpt-5", messages=messages)
    print(response.choices[0].message.content)

