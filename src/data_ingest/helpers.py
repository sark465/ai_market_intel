"""
Helper functions for data ingestion, e.g., retry mechanisms for API calls.
"""

# -----------------------------
# Standard library imports
# -----------------------------
import time
from functools import wraps

# -----------------------------
# Functions
# -----------------------------
def retry_on_exception(max_tries=5, delay=1, backoff=2, allowed_exceptions=(Exception,)):
    """
    Decorator to retry a function call on specified exceptions.

    Args:
        max_tries (int): Maximum number of retries.
        delay (int | float): Initial delay between retries (seconds).
        backoff (int | float): Multiplier for delay after each failure.
        allowed_exceptions (tuple): Exceptions that trigger a retry.

    Returns:
        Function wrapper that retries the decorated function.
    """
    def deco(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tries_left = max_tries
            current_delay = delay
            while tries_left > 0:
                try:
                    return func(*args, **kwargs)
                except allowed_exceptions:
                    tries_left -= 1
                    if tries_left == 0:
                        raise
                    time.sleep(current_delay)
                    current_delay *= backoff
        return wrapper
    return deco
