# AI-Powered Market Intelligence Prototype

## Overview

This repository contains a Python prototype for an AI-powered market intelligence system. The system ingests multiple app datasets, cleans and normalizes them, enriches with real-time App Store data, generates insights using statistical heuristics and LLM prompts, and produces structured reports and creative outputs.

The prototype also supports a Phase 5 extension for analyzing D2C funnel and SEO datasets.

---

## Features

* **Data Ingestion & Cleaning**: Handles messy CSVs with missing values, inconsistent formats, duplicates.
* **App Store Integration**: Fetches real-time app metadata from RapidAPI's App Store Scraper API, with caching, retries, and rate-limit handling.
* **Schema Harmonization**: Unifies Google Play and App Store data into a consistent schema.
* **Insights Generation**: Computes statistical insights, correlations, and confidence scores.
* **LLM Recommendations**: Placeholder for generating actionable recommendations from insights using OpenAI/Gemini/Claude.
* **Phase 5 Extension**: Analyzes Synthetic D2C data for funnel metrics, CAC/ROAS, SEO insights, and generates AI-powered creative outputs (ad headlines, meta descriptions).
* **Export & Reporting**: Outputs combined datasets (CSV), insights (JSON), and Markdown/PDF reports.
* **Query Interface**: Minimal CLI and Streamlit UI for viewing data and insights.

---

## Datasets

1. **Kaggle Google Play Store Apps CSV**

   * App metadata including name, category, rating, installs, size, last updated, type, pricing.
   * Path example: `data/google_play_store.csv`

2. **App Store Scraper API (RapidAPI)**

   * Real-time App Store metadata including ratings, reviews, pricing, rankings.
   * API key and host must be configured in environment variables.

3. **Synthetic D2C Excel (Phase 5)**

   * Funnel metrics, ad campaign data, SEO metrics, revenue data.
   * Used for Phase 5 insights and AI-generated creative outputs.

---

## Installation

```bash
# Clone repository
git clone <repo_url>
cd <repo>

# Create Python environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

---

## Environment Variables

Set the following environment variables for API access:

```bash
export RAPIDAPI_KEY="your_rapidapi_key"
export RAPIDAPI_HOST="your_rapidapi_host"
export LLM_API_KEY="your_llm_api_key"  # OpenAI/Gemini/Claude key
export LLM_PROVIDER="openai"           # or 'gemini'/'claude'
```

---

## Usage

### CLI

```bash
# Combine datasets, enrich, and generate insights
python ai_market_intel_pipeline.py --kaggle data/google_play_store.csv --out data/combined_apps.csv --run-insights

# Optional: limit number of apps enriched via API to reduce cost/time
python ai_market_intel_pipeline.py --kaggle data/google_play_store.csv --out data/combined_apps.csv --run-insights --limit-enrich 100
```

### Streamlit UI

```bash
streamlit run ai_market_intel_pipeline.py --streamlit
```

* Displays the combined dataset and basic insights.
* Requires `--out` dataset to exist from CLI pipeline.

---

## Outputs

* **Combined dataset**: CSV file with unified schema (`data/combined_apps.csv`).
* **Insights**: JSON file with statistical measures, correlations, and LLM recommendations (`data/combined_apps_insights.json`).
* **Report**: Markdown file with insights and recommendations (`data/combined_apps_report.md`).
* **Phase 5**: Funnel and SEO insights with AI-generated ad headlines and meta descriptions.

---

## Notes

* Replace placeholders for RapidAPI and LLM provider before running.
* Phase 5 is optional; requires the synthetic D2C Excel dataset.
* LLM integration in the current prototype is a placeholder; connect to actual API as needed.
* Designed for rapid prototyping; for production, consider modularization, logging, error handling, and secure secrets management.

---

## License

MIT License
