"""REST API routes."""
from flask import Blueprint, request, session, jsonify
from models import movie as movie_model
from models import library as library_model
from recommendation.hybrid import hybrid_recommendations

api_bp = Blueprint('api', __name__)


@api_bp.route('/api/search')
def api_search():
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'results': [], 'people': []})
    return jsonify({
        'results': movie_model.api_search_movies(query, limit=6),
        'people': movie_model.api_search_people(query, limit=4),
    })


@api_bp.route('/api/ratings', methods=['POST'])
def api_ratings():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Login required'})

    data = request.get_json()
    movie_id = data.get('movie_id')
    rating = data.get('rating')

    if not movie_id or not rating or not (1 <= int(rating) <= 5):
        return jsonify({'success': False, 'message': 'Invalid input'})

    library_model.upsert_rating(user_id, movie_id, rating)
    return jsonify({'success': True, 'rating': rating})


@api_bp.route('/api/favorites', methods=['POST'])
def api_favorites():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Login required'})

    data = request.get_json()
    is_favorite = library_model.toggle_favorite(user_id, data.get('movie_id'))
    return jsonify({'success': True, 'is_favorite': is_favorite})


@api_bp.route('/api/watchlist', methods=['POST'])
def api_watchlist():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': 'Login required'})

    data = request.get_json()
    in_watchlist = library_model.toggle_watchlist(
        user_id, data.get('movie_id'), data.get('status', 'Plan to Watch')
    )
    return jsonify({'success': True, 'in_watchlist': in_watchlist})


@api_bp.route('/api/recommendations')
def api_recommendations():
    movie_id = request.args.get('movie_id', type=int, default=1)
    user_id = session.get('user_id')
    recs = hybrid_recommendations(movie_id=movie_id, user_id=user_id, top_n=10)
    return jsonify({'recommendations': recs})
