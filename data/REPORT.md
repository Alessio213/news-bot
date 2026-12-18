# Risultati del bot

## Conto paper contro S&P 500

Dal 2026-12-01 al 2026-12-18 (4 giornate):

| | Rendimento |
|---|---|
| Bot (conto paper) | +0.02% |
| S&P 500 (SPY) | -1.45% |

## Qualità delle previsioni per modello

Ogni segnale forte = operazione virtuale dalla notizia alla chiusura, senza costi né spread.

| Modello | Segnali | Azzeccati | Media per segnale | Somma | Solo UP | Solo DOWN |
|---|---|---|---|---|---|---|
| gemini | 78 | 50% | -0.15% | -11.34% | +0.28% (55) | -1.17% (23) |
| groq | 210 | 52% | -0.07% | -14.82% | +0.17% (134) | -0.50% (76) |

## Attività

- gemini: 3373 notizie valutate (UP 577, DOWN 371, NONE 2425)
- groq: 2606 notizie valutate (UP 591, DOWN 411, NONE 1604)
- Ordini aperti: 52, errori sugli ordini: 0
- Errori registrati: 11 (vedi data/errors.csv)

Modelli attuali: Gemini `gemini-flash-lite-latest`, Groq `openai/gpt-oss-120b`. Ordini veri (paper) dal modello: `gemini`.
