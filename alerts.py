"""
alerts.py — Price Alert Manager (Web Version)
Stores alerts in memory, checks prices, tracks triggered alerts
"""

import yfinance as yf
import json
from datetime import datetime


class AlertManager:
    def __init__(self):
        self.alerts = []          # Active alerts
        self.triggered = []       # Alerts that fired (shown in UI)
        self._id_counter = 1

    def add_alert(self, ticker: str, target_price: float, direction: str) -> str:
        ticker = ticker.upper().strip()
        try:
            price = yf.Ticker(ticker).fast_info.last_price
            if price is None:
                return json.dumps({"error": f"Ticker '{ticker}' not found. Check the symbol."})
        except Exception as e:
            return json.dumps({"error": str(e)})

        alert = {
            "id": self._id_counter,
            "ticker": ticker,
            "target_price": target_price,
            "direction": direction,
            "price_when_set": round(price, 2),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self._id_counter += 1
        self.alerts.append(alert)

        return json.dumps({
            "success": True,
            "message": f"Alert #{alert['id']} set — notify when {ticker} goes {direction} ${target_price}",
            "current_price": round(price, 2),
            "alert_id": alert["id"]
        })

    def check_alerts(self):
        """Check all active alerts against live prices. Move triggered ones."""
        remaining = []
        newly_triggered = []

        for alert in self.alerts:
            try:
                price = yf.Ticker(alert["ticker"]).fast_info.last_price
                if price is None:
                    remaining.append(alert)
                    continue

                hit = (
                    (alert["direction"] == "above" and price >= alert["target_price"]) or
                    (alert["direction"] == "below" and price <= alert["target_price"])
                )

                if hit:
                    fired = {
                        **alert,
                        "triggered_price": round(price, 2),
                        "triggered_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    newly_triggered.append(fired)
                    self.triggered.append(fired)
                else:
                    remaining.append(alert)
            except Exception:
                remaining.append(alert)

        self.alerts = remaining
        return newly_triggered

    def get_all_alerts(self):
        return self.alerts

    def get_triggered(self):
        """Return and clear triggered alerts (so UI only shows new ones)"""
        t = self.triggered.copy()
        self.triggered = []
        return t

    def remove_alert(self, alert_id: int) -> bool:
        before = len(self.alerts)
        self.alerts = [a for a in self.alerts if a["id"] != alert_id]
        return len(self.alerts) < before
