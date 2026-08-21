"""Collaborative filtering using a user-item rating matrix."""
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from .loader import load_ratings_df, load_movies_df


def collaborative_filtering_recommendations(user_id=None, top_n=10):
    """
    Collaborative Filtering using User-Item Rating Matrix
    """
    ratings_df = load_ratings_df()
    movies_df = load_movies_df()

    if ratings_df.empty or len(ratings_df['user_id'].unique()) < 2:
        # If insufficient ratings exist, return popularity fallback
        return movies_df.sort_values(by='imdb_rating', ascending=False).head(top_n).to_dict('records')

    # Build User-Movie Rating Matrix
    user_item_matrix = ratings_df.pivot(index='user_id', columns='movie_id', values='rating').fillna(0)

    if user_id not in user_item_matrix.index:
        return movies_df.sort_values(by='popularity_score', ascending=False).head(top_n).to_dict('records')

    # Compute User Similarity Matrix
    user_sim = cosine_similarity(user_item_matrix)
    user_sim_df = pd.DataFrame(user_sim, index=user_item_matrix.index, columns=user_item_matrix.index)

    # Find similar users
    similar_users = user_sim_df[user_id].sort_values(ascending=False)[1:]

    # Target user's rated movies
    target_ratings = user_item_matrix.loc[user_id]
    unrated_movies = target_ratings[target_ratings == 0].index

    predictions = {}
    for movie in unrated_movies:
        movie_ratings = user_item_matrix[movie]
        weighted_sum = 0
        sim_sum = 0
        for other_user, sim in similar_users.items():
            if movie_ratings[other_user] > 0 and sim > 0:
                weighted_sum += sim * movie_ratings[other_user]
                sim_sum += sim
        if sim_sum > 0:
            predictions[movie] = weighted_sum / sim_sum

    if not predictions:
        return movies_df.sort_values(by='popularity_score', ascending=False).head(top_n).to_dict('records')

    sorted_movie_ids = sorted(predictions, key=predictions.get, reverse=True)[:top_n]
    rec_movies = movies_df[movies_df['id'].isin(sorted_movie_ids)].to_dict('records')
    return rec_movies
