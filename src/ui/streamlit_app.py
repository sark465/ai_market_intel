"""
Streamlit app to visualize AI market intelligence insights and app data.
Displays top insights from processed JSON and a sample of combined app datasets.
"""

# -----------------------------
# Third-party imports
# -----------------------------
import streamlit as st
import pandas as pd

# -----------------------------
# Standard library imports
# -----------------------------
import json
from pathlib import Path
import re

# -----------------------------
# Configure paths
# -----------------------------
try:
    ROOT = Path(__file__).resolve().parents[2]
except Exception:
    ROOT = Path.cwd()

INSIGHTS_FILE = ROOT / "data" / "processed" / "insights.json"
COMBINED_CSV = ROOT / "data" / "processed" / "combined_apps.csv"


st.set_page_config(page_title="Market Intelligence", layout="wide")
st.title("AI Market Intelligence — Play Store + App Store")


# -----------------------------
# Load data functions
# -----------------------------
def fix_and_load_json(file_path: Path) -> dict:
    """
    Load insights JSON, attempting common fixes if parsing fails.

    Args:
        file_path (Path): Path to the JSON file.

    Returns:
        dict: Parsed JSON object with default keys if load fails.
    """
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
        # Common fixes: single quotes → double quotes, remove trailing commas
        text = re.sub(r"'", '"', text)
        text = re.sub(r",(\s*[}\]])", r"\1", text)
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            st.error(f"Failed to parse insights JSON: {e}")
            return {"insights": [], "global_metrics": {}, "recommendations": []}
    st.warning(f"Insights file not found: {file_path}")
    return {"insights": [], "global_metrics": {}, "recommendations": []}


def load_apps(file_path: Path) -> pd.DataFrame:
    """
    Load combined apps CSV into a pandas DataFrame.

    Args:
        file_path (Path): Path to the CSV file.

    Returns:
        pd.DataFrame: DataFrame of apps, empty if load fails.
    """
    if file_path.exists():
        try:
            return pd.read_csv(file_path)
        except pd.errors.ParserError as e:
            st.error(f"Failed to parse CSV: {e}")
            return pd.DataFrame()
        except FileNotFoundError:
            st.warning(f"CSV file not found: {file_path}")
            return pd.DataFrame()
    st.warning(f"Combined CSV file not found: {file_path}")
    return pd.DataFrame()


# -----------------------------
# Load data
# -----------------------------
data = fix_and_load_json(INSIGHTS_FILE)
apps = load_apps(COMBINED_CSV)


# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("Filters")
if not apps.empty and "category" in apps.columns:
    categories = sorted(apps["category"].dropna().unique().tolist())
    selected_category = st.sidebar.selectbox("Category", options=["All"] + categories)
    if selected_category != "All":
        apps = apps[apps["category"] == selected_category]


# -----------------------------
# Show insights
# -----------------------------
st.header("Top Insights")
if data.get("insights"):
    for ins in data.get("insights", []):
        st.subheader(f"{ins.get('title','Insight')} — confidence: {ins.get('confidence')}")
        st.write(ins.get("recommendation", "No recommendation provided."))
        st.write("Supporting stats:", ins.get("supporting_stats", {}))
else:
    st.info("No insights available. Run the insights pipeline first.")


# -----------------------------
# Show apps sample
# -----------------------------
st.header("Apps Sample")
if not apps.empty:
    st.dataframe(apps.head(100))
else:
    st.info("No app data available. Run the data ingestion pipeline first.")


# -----------------------------
# Footer / debug info
# -----------------------------
st.sidebar.markdown("---")
st.sidebar.write(f"Insights file: {INSIGHTS_FILE}")
st.sidebar.write(f"Apps CSV file: {COMBINED_CSV}")
