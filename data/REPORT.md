# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-17 (3 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.05% |
| S&P 500 (SPY) | -2.70% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 61 | 48% | -0.19% | -11.44% | +0.29% (46) | -1.66% (15) |
| groq | 167 | 54% | -0.08% | -13.30% | +0.19% (108) | -0.58% (59) |

## Attività

- gemini: 3118 notizie valutate (UP 534, DOWN 322, NONE 2262)
- groq: 2273 notizie valutate (UP 513, DOWN 339, NONE 1421)
- Ordini aperti: 42, errori sugli ordini: 0
- Errori registrati: 9 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
