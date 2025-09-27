"""
Module to download the Google Play Store dataset from Kaggle using Kaggle API.
Handles loading credentials from .env and saving them to ~/.kaggle/kaggle.json.
"""

# -----------------------------
# Standard library imports
# -----------------------------
import os
import json
import subprocess
from pathlib import Path

# -----------------------------
# Third-party imports
# -----------------------------
from dotenv import load_dotenv

# -----------------------------
# Paths & environment
# -----------------------------
ROOT_DIR = Path(__file__).resolve().parents[2]  # Project root: D:\ai_market_intel
ENV_PATH = ROOT_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

KAGGLE_USERNAME = os.getenv("KAGGLE_USERNAME")
KAGGLE_KEY = os.getenv("KAGGLE_KEY")
OUT_DIR = ROOT_DIR / "data" / "raw"


# -----------------------------
# Functions
# -----------------------------
def ensure_kaggle_credentials():
    """
    Ensure Kaggle credentials exist and write to ~/.kaggle/kaggle.json
    """
    if not KAGGLE_USERNAME or not KAGGLE_KEY:
        raise RuntimeError("Please set KAGGLE_USERNAME and KAGGLE_KEY in your .env file")

    kaggle_json_path = Path.home() / ".kaggle" / "kaggle.json"
    kaggle_json_path.parent.mkdir(parents=True, exist_ok=True)

    content = {"username": KAGGLE_USERNAME, "key": KAGGLE_KEY}
    with open(kaggle_json_path, "w", encoding="utf-8") as f:
        json.dump(content, f, indent=2)
    kaggle_json_path.chmod(0o600)


def download_dataset():
    """
    Download the Google Play Store dataset from Kaggle and unzip to OUT_DIR.
    """
    ensure_kaggle_credentials()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    kaggle_cli = Path.home() / "AppData" / "Roaming" / "Python" / "Python313" / "Scripts" / "kaggle.exe"
    cmd = [
        str(kaggle_cli),
        "datasets",
        "download",
        "-d",
        "lava18/google-play-store-apps",
        "-p",
        str(OUT_DIR),
        "--unzip",
    ]
    print("Running:", " ".join(cmd))
    subprocess.check_call(cmd)
    print("Downloaded to", OUT_DIR)


# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    print("DEBUG >> Using .env from:", ENV_PATH)
    print("DEBUG >> KAGGLE_USERNAME:", KAGGLE_USERNAME)
    print("DEBUG >> KAGGLE_KEY:", KAGGLE_KEY[:6] + "*****" if KAGGLE_KEY else None)
    download_dataset()
