# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-22 (5 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.03% |
| S&P 500 (SPY) | -1.33% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 94 | 49% | -0.11% | -10.81% | +0.27% (57) | -0.71% (37) |
| groq | 239 | 52% | -0.06% | -14.33% | +0.16% (146) | -0.40% (93) |

## Attività

- gemini: 3525 notizie valutate (UP 595, DOWN 411, NONE 2519)
- groq: 2758 notizie valutate (UP 617, DOWN 454, NONE 1687)
- Ordini aperti: 57, errori sugli ordini: 0
- Errori registrati: 11 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
