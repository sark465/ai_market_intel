"""
Command-line interface for viewing and exporting market insights.
"""

import argparse
import json
from pathlib import Path
import sys
from src.report.generate_report import generate_markdown 

# ---------------------------
# Ensure src is in sys.path
# ---------------------------
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT.parent))  # Add the parent folder to path

INSIGHTS_FILE = ROOT / "data" / "processed" / "insights.json"

def show_insights(limit=5):
    """Print top N insights."""
    with open(INSIGHTS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for i, ins in enumerate(data.get("insights", [])[:limit], 1):
        print(f"{i}. {ins.get('title','Insight')} (confidence: {ins.get('confidence')})")
        print("   Recommendation:", ins.get("recommendation"))
        print("   Supporting stats:", ins.get("supporting_stats"))
        print()

def export_md(out=None):
    """Export Markdown report."""
    out = Path(out) if out else ROOT / "data" / "processed" / "executive_report.md"
    generate_markdown()
    print("Exported report to", out)

def main():
    parser = argparse.ArgumentParser(description="View/export market insights.")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--export-md", action="store_true")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    if args.list:
        show_insights(args.limit)
    if args.export_md:
        export_md()

if __name__ == "__main__":
    main()
