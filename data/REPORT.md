# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-31 (8 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.00% |
| S&P 500 (SPY) | -1.99% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 95 | 48% | -0.12% | -11.40% | +0.27% (57) | -0.71% (38) |
| groq | 256 | 52% | -0.06% | -14.72% | +0.15% (157) | -0.38% (99) |

## Attività

- gemini: 3696 notizie valutate (UP 611, DOWN 419, NONE 2666)
- groq: 2929 notizie valutate (UP 645, DOWN 478, NONE 1806)
- Ordini aperti: 58, errori sugli ordini: 0
- Errori registrati: 11 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
