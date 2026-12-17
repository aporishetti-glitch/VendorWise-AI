"""Hindsight memory: retain / recall / reflect. Fails safe so the app never crashes."""
import os
from dotenv import load_dotenv
load_dotenv()

BANK = os.getenv("HINDSIGHT_BANK", "vendorwise_company")
_client = None

def available():
    return os.getenv("HINDSIGHT_URL", "").startswith("http")

def _get():
    global _client
    if _client is None:
        from hindsight_client import Hindsight
        kw = {"base_url": os.getenv("HINDSIGHT_URL")}
        key = os.getenv("HINDSIGHT_API_KEY", "")
        if key and "your_" not in key:
            kw["api_key"] = key
        _client = Hindsight(**kw)
    return _client

def retain(text):
    if not available(): return False
    try:
        _get().retain(bank_id=BANK, content=text); return True
    except Exception as e:
        print("Hindsight retain failed:", e); return False

def recall(query):
    if not available(): return ""
    try:
        return "\n\n".join(r.text for r in _get().recall(bank_id=BANK, query=query).results)[:1500]
    except Exception as e:
        print("Hindsight recall failed:", e); return ""

def reflect(query):
    if not available(): return ""
    try:
        return _get().reflect(bank_id=BANK, query=query).text[:3000]
    except Exception as e:
        print("Hindsight reflect failed:", e); return ""
