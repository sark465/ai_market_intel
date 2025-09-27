"""
Defines the unified schema used across Play Store, App Store, and D2C datasets.
"""

# Unified column names for combined dataset
UNIFIED_COLUMNS = [
    # App metadata (Play Store + App Store)
    "app_name",
    "category",
    "rating",
    "reviews",
    "size",
    "installs",
    "type",
    "price",
    "content_rating",
    "genres",
    "last_updated",
    "current_ver",
    "android_ver",

    # Additional Play Store review fields
    "translated_review",
    "sentiment",
    "sentiment_polarity",
    "sentiment_subjectivity",

    # D2C campaign fields
    "campaign_id",
    "channel",
    "spend_usd",
    "impressions",
    "clicks",
    "signups",
    "first_purchase",
    "repeat_purchase",
    "revenue_usd",
    "seo_category",
    "avg_position",
    "monthly_search_volume",
    "conversion_rate",

    # Source tracking
    "source_list",  # 'playstore', 'appstore', 'd2c', or 'both'
]
