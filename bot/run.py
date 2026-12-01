"""Un giro del bot. Il workflow lo ripete ogni 90 secondi circa durante la seduta."""
import os
import re
import sys
from datetime import timedelta

from . import config, report, storage
from .alpaca import Alpaca, AlpacaError
from .llm import GeminiClassifier, GroqClassifier, build_items
from .strategy import plan_orders, strong_signals, virtual_return
from .util import iso, ny_day, parse_ts, utcnow
from .yahoo import YahooNews


def _title_key(headline):
    t = re.sub(r"[^a-z0-9]+", " ", (headline or "").lower()).strip()
    return "t:" + t if t else None


class Bot:
    def __init__(self, alpaca, classifiers, now=None, dry_run=False, data_dir=None, log=print, yahoo=None):
        self.a = alpaca
        self.yahoo = yahoo                 # seconda fonte di notizie (facoltativa)
        self.status = "ok"                 # "closed" / "pre_open" quando il mercato è chiuso
        self.models = classifiers          # {"gemini": ..., "groq": ...}
        self.now = now or utcnow()
        self.dry = dry_run
        self.dd = data_dir
        self.log = log
        self.state = storage.load_state(data_dir)
        self.errors = []

    # ------------------------------------------------------------------ utilità
    def _err(self, where, e):
        self.errors.append({"time": iso(self.now), "where": where, "detail": str(e)[:500]})
        self.log(f"[errore] {where}: {e}")

    # ------------------------------------------------------------------ giro principale
    def run(self):
        try:
            clock = self.a.clock()
            today = ny_day(self.now)
            mins_to_close = (parse_ts(clock["next_close"]) - self.now).total_seconds() / 60
            if self.dry:
                self.log("Prova a secco: valuto le notizie delle ultime 6 ore, nessun ordine.")
                self.process_news(allow_new=False, lookback_min=360, record_virtual=False)
                return
            if clock["is_open"]:
                prev_open_day = self.state.get("last_open_day")
                self.state["last_open_day"] = today
                self._init_start(today)
                if prev_open_day and prev_open_day != today:
                    self._cleanup_leftovers(today)
                if mins_to_close <= config.CLOSEOUT_BEFORE_CLOSE_MIN:
                    self.closeout(today)
                else:
                    self.process_news(allow_new=mins_to_close > config.NO_NEW_TRADES_BEFORE_CLOSE_MIN)
            else:
                nxt = clock.get("next_open")
                mins_to_open = (parse_ts(nxt) - self.now).total_seconds() / 60 if nxt else 1e9
                self.status = "pre_open" if mins_to_open <= config.PRE_OPEN_WAIT_MIN else "closed"
                pending = self.state.get("last_open_day")
                if pending and self.state.get("last_closeout_day") != pending:
                    self.closeout(pending)
                else:
                    self.log("Mercato chiuso: niente da fare.")
        except AlpacaError as e:
            self._err("alpaca", e)
        finally:
            storage.append("errors.csv", self.errors, self.dd)
            if not self.dry:  # la prova a secco non tocca lo stato del bot vero
                storage.save_state(self.state, self.dd)

    def _init_start(self, today):
        if self.state.get("start_equity") is not None or self.dry:
            return
        self.state["start_day"] = today
        self.state["start_equity"] = float(self.a.account()["equity"])
        self.state["start_spy"] = self.a.latest_prices([config.BENCHMARK]).get(config.BENCHMARK)

    def _cleanup_leftovers(self, today):
        """Primo giro di una nuova giornata: chiude ciò che ieri non si è chiuso."""
        if any(v["day"] != today for v in self.state["open_virtual"]):
            self.log("Chiudo operazioni virtuali rimaste dal giorno prima.")
            self._close_virtual(only_before=today)
        if not self.dry:
            pos = self.a.positions()
            if pos:
                self.a.close_all()
                storage.append("orders.csv", [{"time": iso(self.now), "action": "close_leftover",
                                               "symbol": ",".join(p["symbol"] for p in pos),
                                               "status": "ok", "detail": "posizioni rimaste dal giorno prima"}],
                               self.dd)

    # ------------------------------------------------------------------ notizie → segnali → ordini
    def process_news(self, allow_new=True, lookback_min=None, record_virtual=True):
        # Finestra fissa: il feed pubblica le notizie a blocchi e in ritardo, quindi
        # non riparto dall'ultimo controllo; i doppioni li toglie seen_ids.
        since = self.now - timedelta(minutes=lookback_min or config.MAX_NEWS_AGE_MIN)
        news = self.a.news(config.UNIVERSE, iso(since))
        n_alpaca, n_yahoo = len(news), 0
        if self.yahoo and self._yahoo_due():
            ynews, yerr = self.yahoo.news(config.UNIVERSE, since)
            n_yahoo = len(ynews)
            if yerr:
                self._err("yahoo", f"{len(yerr)} feed non letti, es. {yerr[0]}")
            news = news + ynews
            self.state["yahoo_last"] = iso(self.now)
        # Doppioni: stesso id, oppure stesso titolo arrivato da un'altra fonte.
        seen = set(self.state["seen_ids"])
        fresh = []
        for n in news:
            keys = [k for k in (str(n["id"]), _title_key(n.get("headline"))) if k]
            if any(k in seen for k in keys):
                continue
            seen.update(keys)
            self.state["seen_ids"].extend(keys)
            fresh.append(n)
        self.state["last_news_check"] = iso(self.now)
        items = build_items(fresh, config.UNIVERSE)
        self.log(f"Notizie nuove: {len(fresh)} (in finestra: Alpaca {n_alpaca}, Yahoo {n_yahoo}) "
                 f"| voci da valutare: {len(items)}")
        if not items:
            return

        items_by_id = {it["id"]: it for it in items}
        results = {}
        for name, clf in self.models.items():
            try:
                results[name] = clf.classify(items, self.now)
                for e in getattr(clf, "errors", []):  # blocchi persi, ma il resto è valido
                    self._err(f"llm:{name}", e)
            except Exception as e:  # un modello giù non deve fermare l'altro
                self._err(f"llm:{name}", e)

        storage.append("headlines.csv", [
            {"time": iso(self.now), "model": name, "news_id": items_by_id[rid]["news_id"],
             "symbol": items_by_id[rid]["ticker"], "published": items_by_id[rid]["published"],
             "label": label, "confidence": round(conf, 3), "headline": items_by_id[rid]["headline"]}
            for name, res in results.items() for rid, (label, conf) in res.items()], self.dd)

        signals = {name: strong_signals(res, items_by_id) for name, res in results.items()}
        for name, sigs in signals.items():
            self.log(f"{name}: {len(sigs)} segnali forti " +
                     ", ".join(f"{s['ticker']} {s['label']} {s['confidence']:.2f}" for s in sigs))
        if not record_virtual:
            return
        syms = sorted({s["ticker"] for sigs in signals.values() for s in sigs})
        prices = self.a.latest_prices(syms) if syms else {}
        self._open_virtual(signals, prices)

        primary = config.PRIMARY_MODEL if config.PRIMARY_MODEL in signals else None
        if primary is None and config.FALLBACK_TO_SECONDARY and signals:
            primary = next(iter(signals))
            self.log(f"Modello principale non disponibile: uso {primary} per gli ordini.")
        if primary:
            self._trade(signals[primary], prices, primary, allow_new)

    def _yahoo_due(self):
        last = self.state.get("yahoo_last")
        return self.dry or not last or (self.now - parse_ts(last)).total_seconds() >= config.YAHOO_EVERY_MIN * 60

    def _open_virtual(self, signals, prices):
        today = ny_day(self.now)
        open_keys = {(v["model"], v["symbol"]) for v in self.state["open_virtual"] if v["day"] == today}
        for name, sigs in signals.items():
            for s in sigs:
                if (name, s["ticker"]) in open_keys or not prices.get(s["ticker"]):
                    continue
                self.state["open_virtual"].append({
                    "day": today, "model": name, "symbol": s["ticker"], "label": s["label"],
                    "confidence": round(s["confidence"], 3), "news_id": s["news_id"],
                    "entry_time": iso(self.now), "entry_price": prices[s["ticker"]],
                    "headline": s["headline"][:200]})
                open_keys.add((name, s["ticker"]))

    def _trade(self, signals, prices, model, allow_new):
        if self.dry or not signals:
            return
        positions = {p["symbol"]: p.get("side", "long") for p in self.a.positions()}
        equity = float(self.a.account()["equity"])
        shortable = {}
        for s in signals:
            if s["label"] == "DOWN" and s["ticker"] not in positions:
                try:
                    a = self.a.asset(s["ticker"])
                    shortable[s["ticker"]] = bool(a.get("shortable") and a.get("easy_to_borrow"))
                except AlpacaError as e:
                    self._err(f"asset:{s['ticker']}", e)
        rows = []
        for act in plan_orders(signals, positions, equity, prices, shortable, allow_new=allow_new):
            s = act["signal"]
            row = {"time": iso(self.now), "action": act["type"], "model": model, "symbol": act["symbol"],
                   "side": act.get("side", ""), "qty": act.get("qty", ""), "price_ref": act.get("price", ""),
                   "confidence": round(s["confidence"], 3), "news_id": s["news_id"],
                   "detail": s["headline"][:200]}
            try:
                if act["type"] == "open":
                    self.a.submit_market(act["symbol"], act["qty"], act["side"])
                else:
                    self.a.close_position(act["symbol"])
                row["status"] = "ok"
            except AlpacaError as e:
                row["status"], row["detail"] = "error", str(e)[:300]
            rows.append(row)
            self.log(f"Ordine {row['action']} {row['symbol']} {row['side']} {row['qty']}: {row['status']}")
        storage.append("orders.csv", rows, self.dd)

    # ------------------------------------------------------------------ fine giornata
    def _close_virtual(self, only_before=None):
        keep, to_close = [], []
        for v in self.state["open_virtual"]:
            (to_close if only_before is None or v["day"] < only_before else keep).append(v)
        if not to_close:
            return 0
        prices = self.a.latest_prices(sorted({v["symbol"] for v in to_close}))
        rows = []
        for v in to_close:
            exit_p = prices.get(v["symbol"])
            ret = virtual_return(v["label"], v["entry_price"], exit_p)
            rows.append({**v, "exit_time": iso(self.now), "exit_price": exit_p or "",
                         "ret_pct": round(ret, 4) if ret is not None else ""})
        storage.append("signals.csv", rows, self.dd)
        self.state["open_virtual"] = keep
        return len(rows)

    def closeout(self, day):
        self.log(f"Chiusura di fine giornata ({day}).")
        if not self.dry:
            pos = self.a.positions()
            if pos:
                self.a.close_all()
                storage.append("orders.csv", [{"time": iso(self.now), "action": "close_all",
                                               "symbol": ",".join(p["symbol"] for p in pos),
                                               "status": "ok", "detail": f"{len(pos)} posizioni"}], self.dd)
        closed = self._close_virtual()
        if not self.dry and self.state.get("last_closeout_day") != day:
            n_orders = sum(1 for o in storage.read("orders.csv", self.dd)
                           if o["action"] == "open" and o["status"] == "ok" and ny_day(parse_ts(o["time"])) == day)
            storage.append("daily.csv", [{
                "day": day, "equity": float(self.a.account()["equity"]),
                "spy_price": self.a.latest_prices([config.BENCHMARK]).get(config.BENCHMARK, ""),
                "orders": n_orders, "virtual_closed": closed}], self.dd)
            self.state["last_closeout_day"] = day
        report.write_report(self.dd, self.state)


def build_classifiers():
    models = {}
    if os.environ.get("GEMINI_API_KEY"):
        models["gemini"] = GeminiClassifier(os.environ["GEMINI_API_KEY"])
    if os.environ.get("GROQ_API_KEY"):
        models["groq"] = GroqClassifier(os.environ["GROQ_API_KEY"])
    return models


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    dry = os.environ.get("DRY_RUN", "false").lower() == "true" or "--dry-run" in argv
    models = build_classifiers()
    if not models:
        print("Manca almeno una chiave tra GEMINI_API_KEY e GROQ_API_KEY.")
        return 1
    alpaca = Alpaca(os.environ.get("ALPACA_API_KEY"), os.environ.get("ALPACA_SECRET_KEY"))
    print(f"[{iso(utcnow())}] Avvio {'(PROVA A SECCO, nessun ordine)' if dry else ''}"
          f"| modelli: {', '.join(models)}")
    bot = Bot(alpaca, models, dry_run=dry, yahoo=YahooNews() if config.YAHOO_NEWS else None)
    bot.run()
    if any(e["where"] == "alpaca" for e in bot.errors):
        return 1
    # Codici per il ciclo del workflow: 10 = chiuso per oggi (esci), 11 = apre a breve (aspetta)
    return {"closed": 10, "pre_open": 11}.get(bot.status, 0)


if __name__ == "__main__":
    sys.exit(main())
