"""
===================================================
  StockBot Web App — Flask Backend
  Powered by GROQ AI (FREE) + Yahoo Finance
===================================================
"""
import os
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from groq import Groq
import yfinance as yf
import json
import threading
import time
from datetime import datetime
from alerts import AlertManager

app = Flask(__name__)
CORS(app)

# ─── Groq AI Client (FREE) ────────────────────────
# Get your free key at: https://console.groq.com
groq = Groq(api_key=os.getenv("GROQ_API_KEY")) # 🔑 Replace this

# ─── Global Alert Manager ─────────────────────────
alert_manager = AlertManager()

# ─── Per-session conversation history ─────────────
conversations = {}

# ─── Tools (OpenAI-style, works with Groq) ────────
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get the real-time current price of a stock from Yahoo Finance",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol e.g. AAPL, TSLA, MSFT, INFY.NS, TCS.NS"
                    }
                },
                "required": ["ticker"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_price_alert",
            "description": "Set a price alert that notifies user when stock hits a target price",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "target_price": {"type": "number"},
                    "direction": {
                        "type": "string",
                        "enum": ["above", "below"],
                        "description": "Alert when price goes above or below target"
                    }
                },
                "required": ["ticker", "target_price", "direction"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_stocks",
            "description": "Compare two or more stocks side by side",
            "parameters": {
                "type": "object",
                "properties": {
                    "tickers": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of ticker symbols to compare e.g. ['AAPL', 'MSFT']"
                    }
                },
                "required": ["tickers"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_stock_summary",
            "description": "Get detailed stock info: PE ratio, market cap, 52-week range, analyst rating",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"}
                },
                "required": ["ticker"]
            }
        }
    }
]

SYSTEM_PROMPT = """You are StockBot, a friendly real-time stock price alerting assistant.

You can fetch real-time stock prices, set price alerts, compare stocks, and give summaries.
Always be concise and friendly. Use simple language.
For prices, always show the change % with an up or down arrow.
When setting alerts, confirm clearly with ticker, price, and direction.
For Indian stocks on NSE add .NS suffix (e.g. INFY.NS, TCS.NS, RELIANCE.NS).
Never make up stock prices — always use the get_stock_price tool."""


# ─── Stock Data Functions ──────────────────────────

def get_stock_price(ticker: str) -> str:
    try:
        ticker = ticker.upper().strip()
        info   = yf.Ticker(ticker).fast_info
        price  = info.last_price
        prev   = info.previous_close
        if price is None:
            return json.dumps({"error": f"Ticker '{ticker}' not found."})
        change = round(price - prev, 2)
        pct    = round((change / prev) * 100, 2)
        return json.dumps({
            "ticker": ticker, "price": round(price, 2),
            "change": change, "change_pct": pct,
            "direction": "up" if change >= 0 else "down",
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


def compare_stocks(tickers: list) -> str:
    results = []
    for t in tickers:
        try:
            t    = t.upper().strip()
            info = yf.Ticker(t).fast_info
            price = info.last_price
            prev  = info.previous_close
            if price is None:
                results.append({"ticker": t, "error": "Not found"}); continue
            change = round(price - prev, 2)
            pct    = round((change / prev) * 100, 2)
            results.append({
                "ticker": t, "price": round(price, 2),
                "change": change, "change_pct": pct,
                "year_high": round(info.year_high, 2) if info.year_high else None,
                "year_low":  round(info.year_low, 2)  if info.year_low  else None,
            })
        except Exception as e:
            results.append({"ticker": t, "error": str(e)})
    return json.dumps({"comparison": results})


def get_stock_summary(ticker: str) -> str:
    try:
        ticker = ticker.upper().strip()
        info   = yf.Ticker(ticker).info
        mc     = info.get("marketCap")
        mc_str = ""
        if mc:
            if mc >= 1e12: mc_str = f"${mc/1e12:.2f}T"
            elif mc >= 1e9: mc_str = f"${mc/1e9:.2f}B"
            else: mc_str = f"${mc/1e6:.2f}M"
        return json.dumps({
            "ticker": ticker, "name": info.get("longName", ticker),
            "sector": info.get("sector", "N/A"),
            "price":  info.get("currentPrice") or info.get("regularMarketPrice"),
            "pe_ratio": info.get("trailingPE"), "market_cap": mc_str,
            "52w_high": info.get("fiftyTwoWeekHigh"),
            "52w_low":  info.get("fiftyTwoWeekLow"),
            "analyst":  info.get("recommendationKey", "N/A"),
            "dividend_yield": info.get("dividendYield")
        })
    except Exception as e:
        return json.dumps({"error": str(e)})


def run_tool(tool_name: str, tool_args: dict) -> str:
    if tool_name == "get_stock_price":
        return get_stock_price(tool_args["ticker"])
    elif tool_name == "set_price_alert":
        return alert_manager.add_alert(
            tool_args["ticker"], tool_args["target_price"], tool_args["direction"])
    elif tool_name == "compare_stocks":
        return compare_stocks(tool_args["tickers"])
    elif tool_name == "get_stock_summary":
        return get_stock_summary(tool_args["ticker"])
    return json.dumps({"error": "Unknown tool"})


# ─── Routes ───────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data       = request.json
    user_msg   = data.get("message", "").strip()
    session_id = data.get("session_id", "default")

    if not user_msg:
        return jsonify({"error": "Empty message"}), 400

    if session_id not in conversations:
        conversations[session_id] = []

    history = conversations[session_id]
    history.append({"role": "user", "content": user_msg})

    try:
        response = groq.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
            tools=tools,
            tool_choice="auto",
            max_tokens=1024
        )

        msg = response.choices[0].message

        # Tool-use loop
        while msg.tool_calls:
            history.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id, "type": "function",
                        "function": {"name": tc.function.name, "arguments": tc.function.arguments}
                    } for tc in msg.tool_calls
                ]
            })

            for tc in msg.tool_calls:
                args   = json.loads(tc.function.arguments)
                result = run_tool(tc.function.name, args)
                history.append({"role": "tool", "tool_call_id": tc.id, "content": result})

            response = groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "system", "content": SYSTEM_PROMPT}] + history,
                tools=tools,
                tool_choice="auto",
                max_tokens=1024
            )
            msg = response.choices[0].message

        reply = msg.content or "Sorry, I couldn't process that."
        history.append({"role": "assistant", "content": reply})

        if len(history) > 20:
            conversations[session_id] = history[-20:]

        return jsonify({"reply": reply})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    return jsonify({"alerts": alert_manager.get_all_alerts()})


@app.route("/api/alerts/<int:alert_id>", methods=["DELETE"])
def delete_alert(alert_id):
    return jsonify({"success": alert_manager.remove_alert(alert_id)})


@app.route("/api/alerts/triggered", methods=["GET"])
def get_triggered():
    return jsonify({"triggered": alert_manager.get_triggered()})


@app.route("/api/ticker/<ticker>", methods=["GET"])
def quick_price(ticker):
    return jsonify(json.loads(get_stock_price(ticker)))


# ─── Background Alert Monitor ─────────────────────
def alert_monitor():
    while True:
        alert_manager.check_alerts()
        time.sleep(30)

threading.Thread(target=alert_monitor, daemon=True).start()


if __name__ == "__main__":
    print("\n  📈 StockBot Web Server Starting...")
    print("  🤖 AI Engine : Groq — llama-3.3-70b (FREE)")
    print("  📊 Stock Data: Yahoo Finance (FREE)")
    print("  🌐 Browser   : http://localhost:5000")
    print("  📱 Network   : http://10.75.132.19:5000\n")
    app.run(host="0.0.0.0", port=5000, debug=False)
