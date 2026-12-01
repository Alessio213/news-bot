"""Classificazione delle notizie con modelli linguistici (Gemini e Groq), in blocchi."""
import json
import re
import time

import requests

from . import config
from .util import iso

SLEEP = time.sleep  # sostituibile nei test

SYSTEM_PROMPT = """You are an equity analyst. You receive recent news items, each tied to ONE US stock ticker.
For each item, estimate the most likely direction of THAT stock's price over the remainder of today's
US trading session, as a direct consequence of the news.
Rules:
- label "UP" if the news is clearly positive for that specific stock, "DOWN" if clearly negative,
  "NONE" if neutral, ambiguous, not really about that company, a generic market recap, a list of
  movers, or old/already-known information.
- confidence: a number from 0 to 1, how sure you are that the move happens.
- Be conservative: most news should be NONE.
Respond with JSON only, exactly in this shape:
{"results": [{"id": "<item id>", "label": "UP|DOWN|NONE", "confidence": 0.0}]}"""

LABELS = {"UP", "DOWN", "NONE"}


class LLMError(RuntimeError):
    pass


def build_items(news, universe):
    """Una voce per ogni coppia (notizia, ticker del nostro universo)."""
    uni = set(universe)
    items = []
    for n in news:
        for sym in n.get("symbols") or []:
            if sym in uni:
                items.append({
                    "id": f"{n['id']}:{sym}",
                    "news_id": n["id"],
                    "ticker": sym,
                    "published": n.get("created_at", ""),
                    "headline": (n.get("headline") or "").strip(),
                    "summary": (n.get("summary") or "").strip()[:400],
                })
    return items


def build_user_prompt(items, now):
    payload = [{k: it[k] for k in ("id", "ticker", "published", "headline", "summary")} for it in items]
    return f"Current time (UTC): {iso(now)}\nItems:\n{json.dumps(payload, ensure_ascii=False)}"


def parse_results(text, valid_ids):
    """Estrae {id: (label, confidence)} da una risposta JSON, ignorando quello che non torna."""
    if not text:
        raise LLMError("Risposta vuota")
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not m:
            raise LLMError(f"JSON non valido: {text[:200]}")
        data = json.loads(m.group(0))
    rows = data.get("results", []) if isinstance(data, dict) else data
    out = {}
    for r in rows if isinstance(rows, list) else []:
        if not isinstance(r, dict):
            continue
        rid, label = str(r.get("id", "")), str(r.get("label", "")).upper().strip()
        if rid not in valid_ids or label not in LABELS:
            continue
        try:
            conf = min(1.0, max(0.0, float(r.get("confidence", 0))))
        except (TypeError, ValueError):
            conf = 0.0
        out[rid] = (label, conf)
    return out


class _Base:
    name = "base"

    def __init__(self, session=None):
        self.s = session or requests.Session()

    def _post(self, url, headers, body, retries=3):
        last = None
        for attempt in range(retries + 1):
            r = self.s.request("POST", url, headers=headers, json=body, timeout=60)
            if r.status_code < 400:
                return r.json()
            last = f"{r.status_code}: {r.text[:300]}"
            if r.status_code in (429, 500, 502, 503, 504) and attempt < retries:
                m = re.search(r"try again in ([0-9.]+)s", r.text or "")
                SLEEP(min(float(m.group(1)) + 1, 30) if m else 5 * (attempt + 1))
                continue
            break
        raise LLMError(f"{self.name} -> {last}")

    batch_size = config.LLM_BATCH_SIZE

    def classify(self, items, now):
        """Valuta a blocchi. Se un blocco fallisce tiene gli altri; errore solo se falliscono tutti."""
        out, self.errors = {}, []
        for i in range(0, len(items), self.batch_size):
            chunk = items[i:i + self.batch_size]
            try:
                text = self._ask(build_user_prompt(chunk, now))
            except LLMError as e:
                self.errors.append(str(e))
                continue
            out.update(parse_results(text, {it["id"] for it in chunk}))
        if self.errors and not out:
            raise LLMError(self.errors[0])
        return out


class GeminiClassifier(_Base):
    name = "gemini"

    def __init__(self, api_key, model=config.GEMINI_MODEL, session=None):
        super().__init__(session)
        self.key, self.model = api_key, model

    def _ask(self, user_prompt):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        body = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        data = self._post(url, {"x-goog-api-key": self.key, "Content-Type": "application/json"}, body)
        try:
            parts = data["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts)
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"gemini: risposta inattesa {str(data)[:300]}")


class GroqClassifier(_Base):
    name = "groq"
    batch_size = 15  # il piano gratis di Groq ha un limite di token al minuto basso

    def __init__(self, api_key, model=config.GROQ_MODEL, session=None):
        super().__init__(session)
        self.key, self.model = api_key, model

    def _ask(self, user_prompt):
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        body = {
            "model": self.model,
            "temperature": 0,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": user_prompt}],
            "response_format": {"type": "json_object"},
        }
        try:
            data = self._post(url, headers, body)
        except LLMError as e:
            if "400" not in str(e):
                raise
            # alcuni modelli non supportano la modalità JSON: riprova senza
            data = self._post(url, headers, {k: v for k, v in body.items() if k != "response_format"})
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"groq: risposta inattesa {str(data)[:300]}")
