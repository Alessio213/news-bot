"""Riepilogo dei risultati: scrive data/REPORT.md (leggibile direttamente su GitHub)."""
import os
from collections import defaultdict

from . import config, storage


def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _pct(x):
    return "n/d" if x is None else f"{x:+.2f}%"


def summarize(data_dir=None, state=None):
    state = state or storage.load_state(data_dir)
    lines = ["# Risultati del bot", ""]

    # Conto paper contro S&P 500
    daily = storage.read("daily.csv", data_dir)
    lines += ["## Conto paper contro S&P 500", ""]
    if daily and state.get("start_equity"):
        last = daily[-1]
        acc = (_f(last["equity"]) / state["start_equity"] - 1) * 100
        spy = None
        if state.get("start_spy") and _f(last["spy_price"]):
            spy = (_f(last["spy_price"]) / state["start_spy"] - 1) * 100
        lines += [f"Dal {state['start_day']} al {last['day']} ({len(daily)} giornate):", "",
                  "| | Rendimento |", "|---|---|",
                  f"| Bot (conto paper) | {_pct(acc)} |", f"| S&P 500 (SPY) | {_pct(spy)} |", ""]
    else:
        lines += ["Ancora nessuna giornata completa.", ""]

    # Qualità dei segnali per modello (operazioni virtuali, senza costi)
    sig = storage.read("signals.csv", data_dir)
    lines += ["## Qualità delle previsioni per modello", "",
              "Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.", ""]
    by_model = defaultdict(list)
    for r in sig:
        ret = _f(r["ret_pct"])
        if ret is not None:
            by_model[r["model"]].append((r["label"], ret))
    if by_model:
        lines += ["| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |",
                  "|---|---|---|---|---|---|---|"]
        for model, rows in sorted(by_model.items()):
            rets = [r for _, r in rows]
            up = [r for lab, r in rows if lab == "UP"]
            down = [r for lab, r in rows if lab == "DOWN"]
            hit = sum(1 for r in rets if r > 0) / len(rets) * 100
            avg = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
            lines.append(f"| {model} | {len(rets)} | {hit:.0f}% | {_pct(avg(rets))} | {_pct(sum(rets))} | "
                         f"{_pct(avg(up))} ({len(up)}) | {_pct(avg(down))} ({len(down)}) |")
        lines.append("")
    else:
        lines += ["Ancora nessun segnale chiuso.", ""]

    # Attività
    heads = storage.read("headlines.csv", data_dir)
    orders = storage.read("orders.csv", data_dir)
    errors = storage.read("errors.csv", data_dir)
    labels = defaultdict(lambda: defaultdict(int))
    for h in heads:
        labels[h["model"]][h["label"]] += 1
    lines += ["## Attività", ""]
    for model, c in sorted(labels.items()):
        lines.append(f"- {model}: {sum(c.values())} notizie valutate "
                     f"(UP {c['UP']}, DOWN {c['DOWN']}, NONE {c['NONE']})")
    lines.append(f"- Ordini aperti: {sum(1 for o in orders if o['action'] == 'open' and o['status'] == 'ok')}"
                 f", errori sugli ordini: {sum(1 for o in orders if o['status'] == 'error')}")
    lines.append(f"- Errori registrati: {len(errors)} (vedi data/errors.csv)")
    lines += ["", f"Modelli attuali: Gemini `{config.GEMINI_MODEL}`, Groq `{config.GROQ_MODEL}`. "
                  f"Ordini veri (paper) dal modello: `{config.PRIMARY_MODEL}`."]
    return "\n".join(lines) + "\n"


def write_report(data_dir=None, state=None):
    text = summarize(data_dir, state)
    d = data_dir or config.DATA_DIR
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "REPORT.md"), "w") as f:
        f.write(text)
    return text


if __name__ == "__main__":
    print(write_report())
