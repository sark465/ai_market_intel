"""
Module to clean the Google Play Store dataset.
Processes columns like Installs, Price, Size, Rating, Reviews, and Last Updated.
Saves cleaned data to a processed CSV file.
"""

# -----------------------------
# Standard library imports
# -----------------------------
from pathlib import Path
from datetime import datetime

# -----------------------------
# Third-party imports
# -----------------------------
import pandas as pd
import numpy as np

# -----------------------------
# Paths
# -----------------------------
ROOT = Path(__file__).resolve().parents[2]
RAW_PATH = ROOT / "data" / "raw" / "googleplaystore.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
OUT_CSV = PROCESSED_DIR / "playstore_cleaned.csv"


# -----------------------------
# Helper functions
# -----------------------------
def parse_installs(x):
    """Convert install counts to integer."""
    if pd.isna(x):
        return np.nan
    try:
        return int(str(x).replace(",", "").replace("+", "").strip())
    except Exception:
        return np.nan


def parse_price(x):
    """Convert price to float."""
    if pd.isna(x):
        return 0.0
    s = str(x).strip().lstrip("$")
    try:
        return float(s)
    except Exception:
        return 0.0


def parse_size(x):
    """Convert app size to bytes."""
    if pd.isna(x):
        return np.nan
    s = str(x).strip().lower()
    try:
        if s.endswith("m"):
            return float(s[:-1]) * 1e6
        if s.endswith("k"):
            return float(s[:-1]) * 1e3
        if s == "varies with device":
            return np.nan
        return float(s)
    except Exception:
        return np.nan


def parse_date(x):
    """Parse date strings into datetime objects."""
    if pd.isna(x):
        return pd.NaT
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return pd.to_datetime(x, format=fmt)
        except Exception:
            continue
    return pd.to_datetime(x, errors="coerce")


def clean(df):
    """Clean the Google Play Store DataFrame."""
    # Standardize column names
    df = df.rename(columns=lambda c: c.strip())

    # Core cleaning
    df["Installs"] = df["Installs"].apply(parse_installs)
    df["Price"] = df["Price"].apply(parse_price)
    df["Size"] = df["Size"].apply(parse_size)

    if "Last Updated" in df.columns:
        df["Last Updated"] = df["Last Updated"].apply(parse_date)

    # Coerce numeric columns
    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Reviews"] = pd.to_numeric(df["Reviews"], errors="coerce")

    # Fill missing types
    if "Type" in df.columns:
        df["Type"] = df["Type"].fillna("Free")

    # Drop duplicates
    df = df.drop_duplicates()
    return df


def run(path=None, out_path=OUT_CSV):
    """Run the cleaning pipeline and save the cleaned CSV."""
    path = Path(path) if path else RAW_PATH
    df = pd.read_csv(path)
    df_cleaned = clean(df)
    df_cleaned.to_csv(out_path, index=False)
    print("Cleaned dataset saved to:", out_path)
    return out_path


# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    run()