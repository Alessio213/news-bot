"""Seconda fonte di notizie: i feed RSS di Yahoo Finance (gratis, nessuna chiave).

Un feed per ticker, così sappiamo sempre a quale titolo si riferisce la notizia.
Le notizie vengono restituite nello stesso formato di quelle di Alpaca.
"""
import hashlib
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime

import requests

from .util import iso

URL = "https://feeds.finance.yahoo.com/rss/2.0/headline"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; news-bot/1.0)"}


def parse_rss(text, symbol):
    """Trasforma un feed RSS in notizie formato Alpaca: id, headline, summary, created_at, symbols."""
    out = []
    root = ET.fromstring(text)
    for it in root.iter("item"):
        title = (it.findtext("title") or "").strip()
        pub = it.findtext("pubDate")
        if not title or not pub:
            continue
        try:
            dt = parsedate_to_datetime(pub)
        except (TypeError, ValueError):
            continue
        key = (it.findtext("guid") or it.findtext("link") or title).strip()
        out.append({
            "id": "yh-" + hashlib.sha1(key.encode()).hexdigest()[:16],
            "headline": title,
            "summary": (it.findtext("description") or "").strip(),
            "created_at": iso(dt),
            "symbols": [symbol],
            "source": "yahoo",
            "_dt": dt,
        })
    return out


class YahooNews:
    def __init__(self, session=None, workers=8, timeout=10):
        self.s = session or requests.Session()
        self.workers, self.timeout = workers, timeout

    def fetch(self, symbol):
        r = self.s.get(URL, params={"s": symbol, "region": "US", "lang": "en-US"},
                       headers=HEADERS, timeout=self.timeout)
        if r.status_code != 200:
            raise RuntimeError(f"{symbol}: HTTP {r.status_code}")
        return parse_rss(r.text, symbol)

    def _safe(self, symbol):
        try:
            return self.fetch(symbol), None
        except Exception as e:  # un feed che non risponde non deve fermare gli altri
            return [], str(e)[:120]

    def news(self, symbols, since):
        """Notizie dopo `since` per tutti i simboli. Ritorna (notizie, errori)."""
        merged, errors = {}, []
        with ThreadPoolExecutor(self.workers) as pool:
            for items, err in pool.map(self._safe, symbols):
                if err:
                    errors.append(err)
                for n in items:
                    if n["_dt"] < since:
                        continue
                    if n["id"] in merged:  # stessa notizia sotto più ticker
                        merged[n["id"]]["symbols"] = sorted(set(merged[n["id"]]["symbols"]) | set(n["symbols"]))
                    else:
                        merged[n["id"]] = n
        news = sorted(merged.values(), key=lambda n: n["_dt"])
        for n in news:
            del n["_dt"]
        return news, errors
