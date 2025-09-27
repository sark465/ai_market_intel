"""
Merge Play Store, App Store enrichment, and D2C datasets into a unified schema.
"""

import json
from pathlib import Path
import pandas as pd

# ----------------------------
# Unified schema
# ----------------------------
UNIFIED_COLUMNS = [
    "app_name", "category", "rating", "reviews", "size", "installs",
    "type", "price", "content_rating", "genres", "last_updated",
    "current_ver", "android_ver", "translated_review", "sentiment",
    "sentiment_polarity", "sentiment_subjectivity", "campaign_id",
    "channel", "spend_usd", "impressions", "clicks", "signups",
    "first_purchase", "repeat_purchase", "revenue_usd", "seo_category",
    "avg_position", "monthly_search_volume", "conversion_rate",
    "source_list",
]

# ----------------------------
# Paths
# ----------------------------
ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = ROOT / "data" / "processed"
INTERIM_DIR = ROOT / "data" / "interim"
RAW_DIR = ROOT / "data" / "raw" / "d2c"

CLEANED_CSV = INTERIM_DIR / "playstore_cleaned.csv"
ENRICH_JSON = INTERIM_DIR / "playstore_to_appstore_enrichment.json"
D2C_XLSX = RAW_DIR / "Kasparro_Phase5_D2C_Synthetic_Dataset.xlsx"

OUT_CSV = PROCESSED_DIR / "combined_apps.csv"
OUT_JSON = PROCESSED_DIR / "combined_apps.json"

# Ensure processed dir exists
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# ----------------------------
# Helper functions
# ----------------------------
def map_play_to_unified(row: pd.Series) -> dict:
    return {
        "app_name": row.get("App"),
        "category": row.get("Category"),
        "rating": row.get("Rating"),
        "reviews": int(row.get("Reviews") if pd.notna(row.get("Reviews")) else 0),
        "size": row.get("Size"),
        "installs": row.get("Installs"),
        "type": row.get("Type"),
        "price": row.get("Price"),
        "content_rating": row.get("Content Rating"),
        "genres": row.get("Genres"),
        "last_updated": str(row.get("Last Updated")),
        "current_ver": row.get("Current Ver"),
        "android_ver": row.get("Android Ver"),
        "translated_review": row.get("Translated_Review"),
        "sentiment": row.get("Sentiment"),
        "sentiment_polarity": row.get("Sentiment_Polarity"),
        "sentiment_subjectivity": row.get("Sentiment_Subjectivity"),
        "campaign_id": None, "channel": None, "spend_usd": None,
        "impressions": None, "clicks": None, "signups": None,
        "first_purchase": None, "repeat_purchase": None,
        "revenue_usd": None, "seo_category": None, "avg_position": None,
        "monthly_search_volume": None, "conversion_rate": None,
        "source_list": "playstore",
    }

def map_d2c_to_unified(row: pd.Series) -> dict:
    return {
        "app_name": None, "category": None, "rating": None, "reviews": None,
        "size": None, "installs": row.get("installs"), "type": None, "price": None,
        "content_rating": None, "genres": None, "last_updated": None,
        "current_ver": None, "android_ver": None,
        "translated_review": None, "sentiment": None,
        "sentiment_polarity": None, "sentiment_subjectivity": None,
        "campaign_id": row.get("campaign_id"), "channel": row.get("channel"),
        "spend_usd": row.get("spend_usd"), "impressions": row.get("impressions"),
        "clicks": row.get("clicks"), "signups": row.get("signups"),
        "first_purchase": row.get("first_purchase"), "repeat_purchase": row.get("repeat_purchase"),
        "revenue_usd": row.get("revenue_usd"), "seo_category": row.get("seo_category"),
        "avg_position": row.get("avg_position"),
        "monthly_search_volume": row.get("monthly_search_volume"),
        "conversion_rate": row.get("conversion_rate"),
        "source_list": "d2c",
    }

# ----------------------------
# Merge function
# ----------------------------
def merge_datasets():
    # Load Play Store
    if not CLEANED_CSV.exists():
        raise FileNotFoundError(f"Missing file: {CLEANED_CSV}")
    df_play = pd.read_csv(CLEANED_CSV)

    # Load D2C
    if not D2C_XLSX.exists():
        raise FileNotFoundError(f"Missing file: {D2C_XLSX}")
    df_d2c = pd.read_excel(D2C_XLSX)

    # Load enrichment JSON (optional)
    if ENRICH_JSON.exists():
        with open(ENRICH_JSON, "r", encoding="utf-8") as f:
            enrich = json.load(f)
        print(f"✅ Loaded enrichment: {ENRICH_JSON}")
    else:
        enrich = {}
        print("⚠️ Warning: Enrichment file not found, continuing without App Store data.")

    # Map Play Store
    play_rows = []
    for _, r in df_play.iterrows():
        row = map_play_to_unified(r)
        app_name = row["app_name"]
        app_enrich = enrich.get(app_name, {})
        if app_enrich and not app_enrich.get("error"):
            try:
                apple = app_enrich.get("results", [{}])[0]
                row["category"] = row["category"] or apple.get("primaryGenreName")
                row["rating"] = row["rating"] or apple.get("averageUserRating")
                row["reviews"] = row["reviews"] or apple.get("userRatingCount")
                row["price"] = row["price"] or apple.get("price")
                row["source_list"] = "both"
            except Exception as e:
                print(f"⚠️ Could not enrich {app_name}: {e}")
        play_rows.append(row)

    # Map D2C
    d2c_rows = [map_d2c_to_unified(r) for _, r in df_d2c.iterrows()]

    # Combine
    combined_df = pd.DataFrame(play_rows + d2c_rows, columns=UNIFIED_COLUMNS)

    # Save
    combined_df.to_csv(OUT_CSV, index=False)
    combined_df.to_json(OUT_JSON, orient="records", force_ascii=False)
    print(f"✅ Combined dataset saved to {OUT_CSV} and {OUT_JSON}")

    return OUT_CSV, OUT_JSON

# ----------------------------
# CLI run
# ----------------------------
if __name__ == "__main__":
    merge_datasets()
