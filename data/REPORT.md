# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-23 (6 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.00% |
| S&P 500 (SPY) | -0.60% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 95 | 48% | -0.12% | -11.40% | +0.27% (57) | -0.71% (38) |
| groq | 251 | 53% | -0.05% | -13.74% | +0.16% (153) | -0.39% (98) |

## Attività

- gemini: 3652 notizie valutate (UP 610, DOWN 418, NONE 2624)
- groq: 2885 notizie valutate (UP 640, DOWN 468, NONE 1777)
- Ordini aperti: 58, errori sugli ordini: 0
- Errori registrati: 11 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
