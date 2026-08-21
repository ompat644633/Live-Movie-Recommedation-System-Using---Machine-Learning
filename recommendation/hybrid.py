"""Hybrid recommendation engine combining content-based, collaborative,
and popularity signals."""
from .loader import load_movies_df
from .content_based import content_based_recommendations
from .collaborative import collaborative_filtering_recommendations


def hybrid_recommendations(movie_id, user_id=None, top_n=10):
    """
    Hybrid Recommendation Engine combining:
    - Content-Based Similarity (40%)
    - Collaborative Filtering (30%)
    - Popularity & IMDb/RT Rating Score (30%)
    """
    movies_df = load_movies_df()
    if movies_df.empty:
        return []

    # 1. Content-based scores
    cb_recs = content_based_recommendations(movie_id, top_n=len(movies_df))
    cb_scores = {m['id']: m.get('similarity_score', 0.5) for m in cb_recs}

    # 2. Collaborative scores
    collab_recs = collaborative_filtering_recommendations(user_id, top_n=len(movies_df))
    collab_scores = {m['id']: 0.8 for m in collab_recs}

    # 3. Calculate Hybrid Score for each movie (excluding current target movie)
    hybrid_list = []
    for idx, row in movies_df.iterrows():
        mid = row['id']
        if mid == movie_id:
            continue

        cb_s = cb_scores.get(mid, 0.0)
        col_s = collab_scores.get(mid, 0.0)

        # Rating score normalized to 0-1
        imdb_s = (row['imdb_rating'] / 10.0) if row['imdb_rating'] else 0.8
        rt_s = (row['rt_tomatometer'] / 100.0) if row['rt_tomatometer'] else 0.85
        pop_s = (imdb_s + rt_s) / 2.0

        hybrid_score = (0.45 * cb_s) + (0.25 * col_s) + (0.30 * pop_s)

        movie_dict = dict(row)
        movie_dict['hybrid_score'] = round(hybrid_score, 3)
        hybrid_list.append(movie_dict)

    # Sort by hybrid score descending
    hybrid_list.sort(key=lambda x: x['hybrid_score'], reverse=True)
    return hybrid_list[:top_n]
