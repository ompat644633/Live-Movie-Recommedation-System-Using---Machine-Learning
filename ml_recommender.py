"""Backward-compatible re-export of the recommendation engine.

The real implementation lives in the `recommendation` package. This shim
keeps legacy imports (e.g. test_app.py) working unchanged.
"""
from recommendation import (  # noqa: F401
    load_movies_df,
    load_ratings_df,
    content_based_recommendations,
    collaborative_filtering_recommendations,
    popularity_based_recommendations,
    hybrid_recommendations,
)
