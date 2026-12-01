"""Regole di trading: funzioni pure, facili da testare."""
import math

from . import config


def strong_signals(results, items_by_id, min_conf=None):
    """Tiene solo UP/DOWN sopra la soglia; un segnale per ticker (scarta quelli contraddittori)."""
    min_conf = config.MIN_CONFIDENCE if min_conf is None else min_conf
    by_sym = {}
    for rid, (label, conf) in results.items():
        if label == "NONE" or conf < min_conf or rid not in items_by_id:
            continue
        it = items_by_id[rid]
        by_sym.setdefault(it["ticker"], []).append({**it, "label": label, "confidence": conf})
    out = []
    for sym, sigs in by_sym.items():
        if len({s["label"] for s in sigs}) > 1:
            continue  # notizie positive e negative insieme: meglio non fare nulla
        out.append(max(sigs, key=lambda s: s["confidence"]))
    return sorted(out, key=lambda s: -s["confidence"])


def plan_orders(signals, positions, equity, prices, shortable, allow_new=True,
                pct=None, max_positions=None, allow_short=None):
    """Restituisce le azioni da eseguire.

    positions: {symbol: "long"|"short"}; shortable: {symbol: bool}.
    """
    pct = config.POSITION_PCT if pct is None else pct
    max_positions = config.MAX_POSITIONS if max_positions is None else max_positions
    allow_short = config.ALLOW_SHORT if allow_short is None else allow_short
    actions, open_count = [], len(positions)
    for s in signals:
        sym, want = s["ticker"], ("long" if s["label"] == "UP" else "short")
        held = positions.get(sym)
        if held:
            if held != want:  # notizia nuova in senso opposto: si esce
                actions.append({"type": "close", "symbol": sym, "signal": s})
                open_count -= 1
            continue
        if not allow_new or open_count >= max_positions:
            continue
        if want == "short" and not (allow_short and shortable.get(sym)):
            continue
        price = prices.get(sym)
        if not price or price <= 0:
            continue
        qty = math.floor(equity * pct / price)
        if qty < 1:
            continue
        actions.append({"type": "open", "symbol": sym, "side": "buy" if want == "long" else "sell",
                        "qty": qty, "price": price, "signal": s})
        open_count += 1
    return actions


def virtual_return(label, entry, exit_):
    """Rendimento % di un'operazione virtuale (positivo se il modello aveva ragione)."""
    if not entry or not exit_:
        return None
    r = (exit_ / entry - 1) * 100
    return r if label == "UP" else -r
