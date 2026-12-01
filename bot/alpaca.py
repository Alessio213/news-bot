"""Client minimale per le API di Alpaca (solo conto paper)."""
import requests

from . import config


class AlpacaError(RuntimeError):
    pass


class Alpaca:
    def __init__(self, key, secret, session=None,
                 trading_url=config.TRADING_URL, data_url=config.DATA_URL, feed=config.PRICE_FEED):
        if "paper-api" not in trading_url:
            raise AlpacaError("Per sicurezza questo bot funziona solo con il conto PAPER di Alpaca.")
        if not key or not secret:
            raise AlpacaError("Mancano ALPACA_API_KEY / ALPACA_SECRET_KEY.")
        self.s = session or requests.Session()
        self.h = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}
        self.t = trading_url.rstrip("/")
        self.d = data_url.rstrip("/")
        self.feed = feed

    def _req(self, method, url, params=None, json=None):
        r = self.s.request(method, url, headers=self.h, params=params, json=json, timeout=20)
        if r.status_code >= 400:
            raise AlpacaError(f"{method} {url} -> {r.status_code}: {r.text[:300]}")
        return r.json() if r.text else None

    # --- trading ---
    def clock(self):
        return self._req("GET", f"{self.t}/v2/clock")

    def account(self):
        return self._req("GET", f"{self.t}/v2/account")

    def positions(self):
        return self._req("GET", f"{self.t}/v2/positions") or []

    def asset(self, symbol):
        return self._req("GET", f"{self.t}/v2/assets/{symbol}")

    def submit_market(self, symbol, qty, side):
        body = {"symbol": symbol, "qty": str(int(qty)), "side": side,
                "type": "market", "time_in_force": "day"}
        return self._req("POST", f"{self.t}/v2/orders", json=body)

    def close_position(self, symbol):
        return self._req("DELETE", f"{self.t}/v2/positions/{symbol}")

    def close_all(self):
        return self._req("DELETE", f"{self.t}/v2/positions", params={"cancel_orders": "true"})

    # --- dati ---
    def news(self, symbols, start_iso, end_iso=None, max_pages=10):
        params = {"symbols": ",".join(symbols), "start": start_iso, "limit": 50,
                  "sort": "asc", "include_content": "false"}
        if end_iso:
            params["end"] = end_iso
        out = []
        for _ in range(max_pages):
            data = self._req("GET", f"{self.d}/v1beta1/news", params=params) or {}
            out.extend(data.get("news", []))
            token = data.get("next_page_token")
            if not token:
                break
            params = {**params, "page_token": token}
        return out

    def latest_prices(self, symbols):
        if not symbols:
            return {}
        data = self._req("GET", f"{self.d}/v2/stocks/trades/latest",
                         params={"symbols": ",".join(sorted(set(symbols))), "feed": self.feed}) or {}
        return {sym: float(t["p"]) for sym, t in (data.get("trades") or {}).items() if t and "p" in t}
