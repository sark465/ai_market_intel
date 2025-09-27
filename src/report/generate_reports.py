"""
Generate Markdown report from insights.json
"""

import json
from pathlib import Path
from jinja2 import Template
import datetime

ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = ROOT / "data" / "processed"
INSIGHTS_FILE = PROCESSED_DIR / "insights.json"

def generate_markdown(insights_path=INSIGHTS_FILE,
                      out_md=PROCESSED_DIR / "executive_report.md"):
    """Generate Markdown report from insights.json."""
    with open(insights_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    template = Template("""
# Executive Market Intelligence Report

Generated: {{ ts }}

## Key Metrics
{% for k, v in global_metrics.items() %}
- **{{ k }}**: {{ v }}
{% endfor %}

## Top Insights
{% for i in insights %}
### {{ loop.index }}. {{ i.title or i.get('title','Insight') }} (confidence: {{ i.confidence }})
- **Recommendation**: {{ i.recommendation }}
- **Supporting stats**: {{ i.supporting_stats }}
{% endfor %}
""")

    rendered = template.render(
        ts=str(datetime.datetime.utcnow()),
        global_metrics=data.get("global_metrics", {}),
        insights=data.get("insights", [])
    )

    out_md.parent.mkdir(parents=True, exist_ok=True)
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(rendered)

    print("Wrote markdown report to", out_md)
    return out_md
