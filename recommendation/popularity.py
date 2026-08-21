"""Popularity-based filtering: top rated, RT top, trending."""
from .loader import load_movies_df


def popularity_based_recommendations(category='top_rated', top_n=10):
    """
    Popularity-Based Filtering: Top Rated, Most Popular, Trending, Top Box Office
    """
    df = load_movies_df()
    if df.empty:
        return []

    if category == 'top_rated':
        result = df.sort_values(by='imdb_rating', ascending=False)
    elif category == 'rt_top':
        result = df.sort_values(by='rt_tomatometer', ascending=False)
    elif category == 'trending':
        result = df.sort_values(by='popularity_score', ascending=False)
    else:
        result = df.sort_values(by='popularity_score', ascending=False)

    return result.head(top_n).to_dict('records')
