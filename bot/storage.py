"""Stato del bot e registri CSV nella cartella data/."""
import csv
import json
import os

from . import config

HEADERS = {
    "headlines.csv": ["time", "model", "news_id", "symbol", "published", "label", "confidence", "headline"],
    "signals.csv": ["day", "model", "symbol", "label", "confidence", "news_id", "entry_time", "entry_price",
                    "exit_time", "exit_price", "ret_pct", "headline"],
    "orders.csv": ["time", "action", "model", "symbol", "side", "qty", "price_ref", "confidence",
                   "news_id", "status", "detail"],
    "daily.csv": ["day", "equity", "spy_price", "orders", "virtual_closed"],
    "errors.csv": ["time", "where", "detail"],
}

DEFAULT_STATE = {"seen_ids": [], "last_news_check": None, "open_virtual": [],
                 "last_open_day": None, "last_closeout_day": None,
                 "start_day": None, "start_equity": None, "start_spy": None, "yahoo_last": None}


def _path(name, data_dir=None):
    return os.path.join(data_dir or config.DATA_DIR, name)


def load_state(data_dir=None):
    p = _path("state.json", data_dir)
    if not os.path.exists(p):
        return json.loads(json.dumps(DEFAULT_STATE))
    with open(p) as f:
        return {**DEFAULT_STATE, **json.load(f)}


def save_state(state, data_dir=None):
    os.makedirs(data_dir or config.DATA_DIR, exist_ok=True)
    state["seen_ids"] = state["seen_ids"][-10000:]
    with open(_path("state.json", data_dir), "w") as f:
        json.dump(state, f, indent=1)


def append(name, rows, data_dir=None):
    if not rows:
        return
    os.makedirs(data_dir or config.DATA_DIR, exist_ok=True)
    p = _path(name, data_dir)
    new = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS[name], extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerows(rows)


def read(name, data_dir=None):
    p = _path(name, data_dir)
    if not os.path.exists(p):
        return []
    with open(p, newline="") as f:
        return list(csv.DictReader(f))
