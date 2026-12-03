# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-03 (2 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.12% |
| S&P 500 (SPY) | +0.14% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 47 | 47% | -0.20% | -9.22% | +0.45% (33) | -1.72% (14) |
| groq | 139 | 53% | -0.09% | -11.98% | +0.27% (85) | -0.65% (54) |

## Attività

- gemini: 2803 notizie valutate (UP 461, DOWN 301, NONE 2041)
- groq: 1958 notizie valutate (UP 423, DOWN 306, NONE 1229)
- Ordini aperti: 32, errori sugli ordini: 0
- Errori registrati: 9 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
