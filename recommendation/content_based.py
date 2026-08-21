"""Content-based filtering using TF-IDF and cosine similarity."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .loader import load_movies_df


def content_based_recommendations(movie_id, top_n=10):
    """
    Content-Based Filtering using TF-IDF Vectorizer and Cosine Similarity
    Combines Genres, Plot Summary, Director, Cast, and Keywords.
    """
    df = load_movies_df()
    if df.empty:
        return []

    if movie_id not in df['id'].values:
        # Fallback to top popularity movies if movie_id is not in df
        return df.sort_values(by='popularity_score', ascending=False).head(top_n).to_dict('records')

    # Construct soup of text features
    df['content_soup'] = (
        df['genres'].fillna('') + ' ' +
        df['plot_summary'].fillna('') + ' ' +
        df['director'].fillna('') + ' ' +
        df['cast'].fillna('') + ' ' +
        df['keywords'].fillna('')
    )

    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(df['content_soup'])

    # Get target index
    target_idx = df[df['id'] == movie_id].index[0]
    cosine_sim = cosine_similarity(tfidf_matrix[target_idx], tfidf_matrix).flatten()

    # Get top similar indices excluding target
    similar_indices = cosine_sim.argsort()[::-1]
    similar_indices = [i for i in similar_indices if i != target_idx][:top_n]

    recommendations = df.iloc[similar_indices].copy()
    recommendations['similarity_score'] = cosine_sim[similar_indices]
    return recommendations.to_dict('records')
