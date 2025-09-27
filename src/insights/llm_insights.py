"""
Module to generate market insights from combined app datasets using local Hugging Face LLM.
It computes summary statistics, crafts prompts, queries Flan-T5-small locally, and writes
a validated insights JSON.
"""

# -----------------------------
# Standard library imports
# -----------------------------
import os
import sys
import json
import re
from pathlib import Path

# -----------------------------
# Third-party imports
# -----------------------------
import pandas as pd
from jinja2 import Template
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# -----------------------------
# Local imports
# -----------------------------
from src.insights.stats_validation import basic_stats, confidence_from_sample_size

# -----------------------------
# Environment setup
# -----------------------------
ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = ROOT / "data" / "processed"
INSIGHTS_OUT = PROCESSED_DIR / "insights.json"

SYSTEM_PROMPT = """
You are a data-savvy product-market analyst. Given the aggregated app dataset summary and sample rows, produce:
1) Top 5 actionable insights for product/marketing teams (short bullet each)
2) For each insight provide: supporting stats, an estimated confidence (0-1), and a short recommended next action (1 sentence)
3) Provide a JSON object with keys: insights (list), global_metrics (dict), recommendations (list)
Be concise and numeric where possible.
"""

# -----------------------------
# Functions
# -----------------------------
def craft_prompt(global_metrics: dict, sample_rows: list, ask: str = "") -> str:
    """
    Craft a prompt for the LLM given global metrics and sample rows.
    """
    template = Template("""
Global metrics:
{{ global_metrics | tojson }}

Sample rows:
{{ sample_rows | tojson }}

{{ ask }}
Please return only valid JSON with keys: insights, global_metrics, recommendations.
""")
    return template.render(global_metrics=global_metrics, sample_rows=sample_rows, ask=ask)


def generate_text(prompt: str, max_tokens: int = 300) -> str:
    """
    Generate text using Flan-T5-small locally.
    """
    tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-small")
    model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-small")
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=max_tokens)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)


def make_insights(combined_csv: str, top_n: int = 50) -> Path:
    """
    Generate insights from a combined CSV of Play Store + App Store apps using Flan-T5-small locally.
    """
    df = pd.read_csv(combined_csv)
    numeric_cols = [
        "rating", "reviews", "installs",
        "price", "apple_rating", "apple_reviews_count", "apple_price"
    ]
    numeric_cols = [c for c in numeric_cols if c in df.columns]
    global_metrics = basic_stats(df, numeric_cols)
    sample_rows = df.head(20).to_dict(orient="records")

    prompt = craft_prompt(
        global_metrics, sample_rows,
        ask="Highlight category-wise growth signals and pricing mismatch across stores."
    )

    try:
        text = generate_text(SYSTEM_PROMPT + "\n" + prompt, max_tokens=500)

        # Attempt to parse JSON from model output
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            parsed = json.loads(match.group(0))
            for ins in parsed.get("insights", []):
                if "confidence" not in ins:
                    ins["confidence"] = confidence_from_sample_size(len(df))
            parsed["global_metrics"] = global_metrics

            PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
            with open(INSIGHTS_OUT, "w", encoding="utf-8") as f:
                json.dump(parsed, f, indent=2, ensure_ascii=False)

            print("Wrote insights to", INSIGHTS_OUT)
            return INSIGHTS_OUT

    except Exception as e:
        print(f"LLM failed or produced invalid JSON: {e}")

    # Fallback if model fails
    fallback = {
        "insights": [
            {
                "title": "fallback - insufficient LLM JSON",
                "confidence": confidence_from_sample_size(len(df)),
                "supporting_stats": {},
                "recommendation": "Rerun with different prompt or model."
            }
        ],
        "global_metrics": global_metrics,
        "recommendations": []
    }
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(INSIGHTS_OUT, "w", encoding="utf-8") as f:
        json.dump(fallback, f, indent=2, ensure_ascii=False)

    return INSIGHTS_OUT


# -----------------------------
# CLI
# -----------------------------
if __name__ == "__main__":
    csv_file = sys.argv[1] if len(sys.argv) > 1 else PROCESSED_DIR / "combined_apps.csv"
    if not Path(csv_file).exists():
        raise FileNotFoundError(f"Combined CSV not found at {csv_file}")
    make_insights(str(csv_file))
