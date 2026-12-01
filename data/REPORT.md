# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-01 (1 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.06% |
| S&P 500 (SPY) | +0.25% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 21 | 43% | -0.09% | -1.98% | -0.05% (19) | -0.55% (2) |
| groq | 45 | 60% | +0.06% | +2.65% | +0.17% (35) | -0.34% (10) |

## Attività

- gemini: 1485 notizie valutate (UP 292, DOWN 123, NONE 1070)
- groq: 641 notizie valutate (UP 200, DOWN 69, NONE 372)
- Ordini aperti: 10, errori sugli ordini: 0
- Errori registrati: 5 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
