# news-bot

Esperimento di **day trading su notizie valutate da AI**, solo su conto **paper** (soldi finti) di Alpaca.

## Come funziona

1. A mercato USA aperto (15:30–22:00 ora italiana) GitHub Actions tiene acceso il bot, che fa un giro ogni 90 secondi.
2. Il bot scarica le notizie nuove (feed di Alpaca + RSS di Yahoo Finance) su 100 azioni USA: 50 grandi e 50 più volatili.
3. Due modelli le valutano in un'unica richiesta: **Gemini** e **GPT-OSS 120B su Groq**.
   Per ogni notizia: `UP`, `DOWN` o `NONE`, con una fiducia da 0 a 1.
4. Solo i segnali con fiducia ≥ 0,7 contano:
   - il modello principale (Gemini) apre **ordini veri sul conto paper**: compra se `UP`, vende allo scoperto se `DOWN`,
     5% del conto per operazione, massimo 10 posizioni;
   - **entrambi** i modelli aprono anche un'operazione **virtuale**, per confrontarli alla pari.
5. Niente nuove entrate negli ultimi 30 minuti; 25 minuti prima della chiusura **chiude tutto**.
6. Tutto finisce in `data/`: il riepilogo è in **`data/REPORT.md`**.

Il bot si rifiuta di partire se non è collegato al conto paper.

## Configurazione (una volta)

In **Settings → Secrets and variables → Actions → Secrets**:

| Nome | Cosa |
|---|---|
| `ALPACA_API_KEY` | Key ID del conto paper Alpaca |
| `ALPACA_SECRET_KEY` | Secret Key del conto paper Alpaca |
| `GEMINI_API_KEY` | chiave di Google AI Studio |
| `GROQ_API_KEY` | chiave di console.groq.com |

In **Settings → Actions → General → Workflow permissions**: *Read and write permissions*.

Facoltativo, in **Variables** (stessa pagina, scheda Variables):

| Nome | Default | Cosa |
|---|---|---|
| `GEMINI_MODEL` | `gemini-flash-latest` | modello Gemini |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | modello Groq |
| `PRIMARY_MODEL` | `gemini` | chi piazza gli ordini paper (`gemini` o `groq`) |
| `MIN_CONFIDENCE` | `0.7` | soglia di fiducia |

## Provarlo subito

**Actions → news-bot → Run workflow**, con *Prova a secco* spuntato: valuta le notizie (anche a mercato chiuso,
ultime 6 ore) senza piazzare ordini. Il risultato si vede nel log del giro e in `data/headlines.csv`.

## Leggere i risultati

- `data/REPORT.md`: bot contro S&P 500 e qualità delle previsioni di ciascun modello
- `data/headlines.csv`: ogni notizia con il giudizio dei modelli
- `data/signals.csv`: operazioni virtuali con rendimento
- `data/orders.csv`: ordini veri sul conto paper
- `data/errors.csv`: problemi (chiavi, limiti dei modelli, ecc.)

## Fermarlo

**Actions → news-bot → ⋯ → Disable workflow.**
