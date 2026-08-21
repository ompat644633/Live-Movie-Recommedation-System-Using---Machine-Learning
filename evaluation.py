"""Backward-compatible re-export of the evaluation pipeline.

The real implementation lives in `recommendation.evaluation`.
"""
from recommendation.evaluation import (  # noqa: F401
    evaluate,
    build_catalog,
    build_id_to_genres,
    generate_synthetic_ratings,
    BaselineModel,
    UserUserCF,
    rmse,
    mae,
    accuracy,
    precision_recall_f1_at_k,
)
