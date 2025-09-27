"""
Module for basic statistics computation and confidence estimation
used in app dataset insights.
"""

# -----------------------------
# Standard library imports
# -----------------------------
# (none needed here)

# -----------------------------
# Third-party imports
# -----------------------------
import pandas as pd
import numpy as np

# -----------------------------
# Functions
# -----------------------------
def basic_stats(df: pd.DataFrame, cols: list) -> dict:
    """Return simple stats for given numeric columns."""
    stats = {}
    for c in cols:
        if c in df.columns:
            stats[c] = {
                "mean": df[c].mean(),
                "median": df[c].median(),
                "min": df[c].min(),
                "max": df[c].max(),
                "std": df[c].std()
            }
    return stats

def confidence_from_sample_size(n: int) -> float:
    """Return a confidence estimate (0-1) based on sample size."""
    return min(1.0, np.log1p(n)/10)