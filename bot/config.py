"""Impostazioni del bot. Quasi tutto si può cambiare con le "Variables" del repository GitHub."""
import os


def _env(name, default):
    value = os.environ.get(name)
    return value if value not in (None, "") else default


# 50 azioni USA grandi e liquide + 50 più volatili. Modifica liberamente.
UNIVERSE = [
    "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "AVGO", "TSLA", "BRK.B", "LLY",
    "JPM", "V", "WMT", "ORCL", "MA", "XOM", "NFLX", "COST", "JNJ", "HD",
    "PG", "ABBV", "BAC", "PLTR", "AMD", "KO", "CVX", "CSCO", "GE", "CRM",
    "TMUS", "WFC", "IBM", "PM", "MS", "GS", "UNH", "ABT", "MCD", "LIN",
    "INTU", "AXP", "NOW", "DIS", "MU", "QCOM", "PEP", "CAT", "TXN", "AMAT",
    # Titoli più volatili e più presenti nelle notizie
    "COIN", "SMCI", "MSTR", "SOFI", "HOOD", "RIVN", "LCID", "NIO", "ARM", "SNOW",
    "SHOP", "UBER", "ABNB", "RBLX", "DKNG", "AFRM", "UPST", "MARA", "RIOT", "IONQ",
    "RGTI", "QBTS", "SOUN", "BBAI", "PATH", "NET", "CRWD", "DDOG", "ZS", "PANW",
    "MRVL", "INTC", "TSM", "BABA", "PDD", "NKE", "BA", "F", "GM", "DAL",
    "CCL", "AAL", "PYPL", "XYZ", "ROKU", "SNAP", "TTD", "CVNA", "HIMS", "APP",
]
BENCHMARK = "SPY"

# Endpoint: il bot si rifiuta di partire se non è il conto paper.
TRADING_URL = _env("ALPACA_TRADING_URL", "https://paper-api.alpaca.markets")
DATA_URL = _env("ALPACA_DATA_URL", "https://data.alpaca.markets")
PRICE_FEED = _env("ALPACA_FEED", "iex")  # "iex" è il feed gratuito

# Modelli. I nomi si possono cambiare dalle Variables del repo senza toccare il codice.
GEMINI_MODEL = _env("GEMINI_MODEL", "gemini-flash-latest")
GROQ_MODEL = _env("GROQ_MODEL", "openai/gpt-oss-120b")
PRIMARY_MODEL = _env("PRIMARY_MODEL", "gemini")  # quale modello piazza gli ordini veri (paper)
FALLBACK_TO_SECONDARY = _env("FALLBACK_TO_SECONDARY", "true").lower() == "true"

# Regole di trading
MIN_CONFIDENCE = float(_env("MIN_CONFIDENCE", "0.7"))
POSITION_PCT = float(_env("POSITION_PCT", "0.05"))       # 5% del conto per operazione
MAX_POSITIONS = int(_env("MAX_POSITIONS", "10"))
ALLOW_SHORT = _env("ALLOW_SHORT", "true").lower() == "true"
MAX_NEWS_AGE_MIN = int(_env("MAX_NEWS_AGE_MIN", "60"))   # notizie più vecchie: ignorate
NO_NEW_TRADES_BEFORE_CLOSE_MIN = 30                      # niente nuove entrate a fine giornata
CLOSEOUT_BEFORE_CLOSE_MIN = 25                           # chiude tutto prima della chiusura
LLM_BATCH_SIZE = 40                                      # notizie per singola richiesta

# Seconda fonte di notizie (Yahoo Finance RSS, gratis): ogni quanti minuti rileggerla
YAHOO_NEWS = _env("YAHOO_NEWS", "true").lower() == "true"
YAHOO_EVERY_MIN = float(_env("YAHOO_EVERY_MIN", "3"))
PRE_OPEN_WAIT_MIN = 45                                   # se apre entro 45 min, il ciclo aspetta

DATA_DIR = _env("DATA_DIR", "data")
