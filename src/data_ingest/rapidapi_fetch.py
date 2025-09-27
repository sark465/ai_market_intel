"""
Module to fetch additional app information from RapidAPI.
Provides functions to fetch individual apps or search by term and
enrich a Play Store CSV with App Store data.
"""

# -----------------------------
# Standard library imports
# -----------------------------
import os
import json
import time
from pathlib import Path
import sys

# -----------------------------
# Third-party imports
# -----------------------------
import requests
import pandas as pd
from tqdm import tqdm
from dotenv import load_dotenv

# -----------------------------
# Local imports
# -----------------------------
from src.data_ingest.helpers import retry_on_exception  # absolute import

# -----------------------------
# Environment setup
# -----------------------------
ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

RAPIDAPI_HOST = os.getenv("RAPIDAPI_HOST")
RAPIDAPI_KEY = os.getenv("RAPIDAPI_KEY")

OUT_DIR = ROOT_DIR / "data" / "interim"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "x-rapidapi-host": RAPIDAPI_HOST,
    "x-rapidapi-key": RAPIDAPI_KEY,
}

BASE_URL = f"https://{RAPIDAPI_HOST}"


# -----------------------------
# Functions
# -----------------------------
@retry_on_exception(
    max_tries=4, delay=1, backoff=2, allowed_exceptions=(requests.RequestException,)
)
def fetch_app_by_id(app_id: str) -> dict:
    """
    Fetch app details by app ID from RapidAPI.
    """
    url = f"{BASE_URL}/app/{app_id}"
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    return response.json()


@retry_on_exception(
    max_tries=4, delay=1, backoff=2, allowed_exceptions=(requests.RequestException,)
)
def search_app_by_term(term: str) -> dict:
    """
    Search for apps by a keyword/term.
    """
    url = f"{BASE_URL}/search"
    params = {"term": term}
    response = requests.get(url, headers=HEADERS, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def enrich_playstore_csv(
    csv_path: str, sample_limit: int = None, key_col: str = "App"
) -> Path:
    """
    Enrich a Play Store CSV by fetching App Store data via RapidAPI.

    Args:
        csv_path (str): Path to Play Store CSV.
        sample_limit (int): Maximum number of apps to process.
        key_col (str): Column name for app identifiers.

    Returns:
        Path: Path to the output JSON file with enriched data.
    """
    df = pd.read_csv(csv_path)
    apps = df[key_col].dropna().unique()
    if sample_limit:
        apps = apps[:sample_limit]

    results = {}
    for app in tqdm(apps, desc="Fetching App Store data"):
        try:
            results[app] = search_app_by_term(app)
            time.sleep(0.3)  # be gentle with API
        except requests.RequestException as e:
            results[app] = {"error": str(e)}

    out_file = OUT_DIR / "playstore_to_appstore_enrichment.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print("Wrote enrichment to", out_file)
    return out_file


# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    csv_file = sys.argv[1] if len(sys.argv) > 1 else str(ROOT_DIR / "data/raw/google_play_apps.csv")
    enrich_playstore_csv(csv_file, sample_limit=None)
