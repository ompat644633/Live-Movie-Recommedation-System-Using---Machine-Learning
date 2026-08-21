"""Recommendation package: ML engine for content-based, collaborative,
popularity, and hybrid recommendations, plus offline evaluation.

Public API (also mirrored by the legacy `ml_recommender` shim):
- load_movies_df / load_ratings_df
- content_based_recommendations
- collaborative_filtering_recommendations
- popularity_based_recommendations
- hybrid_recommendations
- evaluate
"""
from .loader import load_movies_df, load_ratings_df
from .content_based import content_based_recommendations
from .collaborative import collaborative_filtering_recommendations
from .popularity import popularity_based_recommendations
from .hybrid import hybrid_recommendations
from .evaluation import evaluate

__all__ = [
    'load_movies_df', 'load_ratings_df',
    'content_based_recommendations',
    'collaborative_filtering_recommendations',
    'popularity_based_recommendations',
    'hybrid_recommendations',
    'evaluate',
]
