import os
import json
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

RAW_DIR = Path(__file__).parent.parent / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

API_KEY = os.getenv("FX_API_KEY")
BASE_URL = "https://www.alphavantage.co/query"


def fetch_fx_daily(from_ccy: str, to_ccy: str, outputsize: str = "compact") -> dict:
    params = {
        "function": "FX_DAILY",
        "from_symbol": from_ccy,
        "to_symbol": to_ccy,
        "outputsize": outputsize,
        "apikey": API_KEY,
    }
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    path = RAW_DIR / f"fx_{from_ccy}_{to_ccy}_{timestamp}.json"
    path.write_text(json.dumps(data, indent=2))
    print(f"[ingest] {from_ccy}/{to_ccy} → {path.name}")
    return data
