# 📈 StockBot Web App
### Real-Time Stock Price Alerting Chatbot
**Powered by Claude AI + Yahoo Finance | Works on any device via browser**

---

## 📁 Project Structure

```
stockbot_web/
│
├── app.py              ← Flask backend (the server)
├── alerts.py           ← Alert management logic
├── requirements.txt    ← Python packages to install
├── templates/
│   └── index.html      ← The full web UI (frontend)
└── README.md           ← This guide
```

---

## ⚙️ Setup — Step by Step

### Step 1 — Install Python
Download Python 3.10+ from https://python.org
Verify: `python --version`

---

### Step 2 — Install required packages
Open terminal in your project folder and run:
```bash
pip install -r requirements.txt
```

Installs: `flask`, `flask-cors`, `anthropic`, `yfinance`

---

### Step 3 — Get your Anthropic API Key
1. Go to https://console.anthropic.com
2. Sign up / log in
3. Click **API Keys** → **Create Key**
4. Copy the key (starts with `sk-ant-...`)

---

### Step 4 — Add your API Key
Open `app.py` and find line near top:
```python
claude = anthropic.Anthropic(api_key="YOUR_ANTHROPIC_API_KEY_HERE")
```
Replace with your actual key:
```python
claude = anthropic.Anthropic(api_key="sk-ant-xxxxxxxxxxxxxxxxxxxx")
```

---

### Step 5 — Run the server
```bash
python app.py
```

You'll see:
```
📈 StockBot Web Server Starting...
🌐 Open in browser: http://localhost:5000
📱 On same WiFi network: http://<your-ip>:5000
```

---

### Step 6 — Open in browser
- **Your computer:** http://localhost:5000
- **Phone/tablet on same WiFi:** http://192.168.x.x:5000

> To find your IP: run `ipconfig` (Windows) or `ifconfig` (Mac/Linux)

---

## 💬 What You Can Do

| You say | What happens |
|---|---|
| "What is the price of AAPL?" | Shows Apple live price |
| "Alert me when TSLA goes above $260" | Sets a watchlist alert |
| "Alert me when INFY.NS drops below 1800" | Below alert for Indian stock |
| "Compare MSFT and GOOGL" | Side-by-side comparison |
| "Give me a summary of NVDA" | Detailed info + analyst rating |

---

## 🔔 How Price Alerts Work

1. You say: *"Alert me when TSLA goes above $260"*
2. StockBot stores that alert (visible in left sidebar)
3. Every **30 seconds**, the server checks all alerts vs live prices
4. When triggered → you get a **toast popup** + message in chat
5. Alert is removed from active list automatically

---

## 🌐 Access From Any Device on Your Network

When the server is running, any device on the **same WiFi network** can open:
```
http://<your-computer-ip>:5000
```

Examples:
- Your phone: open browser → type the IP → use it like an app!
- Tablet, another laptop — same thing

---

## 🚀 Deploy to the Internet (Optional — Free)

To make it accessible from **anywhere in the world**, deploy to a free cloud service:

### Option A — Render.com (Easiest)
1. Push your code to GitHub
2. Go to https://render.com → New Web Service
3. Connect your GitHub repo
4. Set start command: `python app.py`
5. Add environment variable: `ANTHROPIC_API_KEY=sk-ant-xxx`
6. Done! You get a public URL like `https://stockbot-xyz.onrender.com`

### Option B — Railway.app
1. Go to https://railway.app
2. Deploy from GitHub — similar steps

---

## 🐛 Common Errors & Fixes

| Error | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `AuthenticationError` | Check your Anthropic API key in app.py |
| `Port 5000 already in use` | Change `port=5000` to `port=5001` in app.py |
| Blank page | Make sure `templates/index.html` is in the right folder |
| Stock not found | Use correct ticker. Indian stocks: add `.NS` (e.g. `TCS.NS`) |

---

## 📱 Indian Stocks

For NSE (National Stock Exchange) stocks, add `.NS`:
- Infosys → `INFY.NS`
- TCS → `TCS.NS`
- Reliance → `RELIANCE.NS`
- Wipro → `WIPRO.NS`

For BSE, add `.BO` instead.

---

## 🏗️ How It Works (Simple)

```
Browser (HTML + JS)
      ↕ HTTP requests
Flask Server (app.py)
      ↕ tool calls
Claude AI  ←→  Yahoo Finance (yfinance)
      ↕
AlertManager (alerts.py) ← background thread checks every 30s
```

---

*Built with Flask, Claude AI (Anthropic), and Yahoo Finance (yfinance)*
