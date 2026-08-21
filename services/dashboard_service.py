"""User dashboard business logic."""
from models import user as user_model
from models import library as library_model


def get_dashboard_context(user_id):
    return {
        'user': user_model.get_user_by_id(user_id),
        'favorites': library_model.get_favorites(user_id),
        'watchlist': library_model.get_watchlist(user_id),
        'search_history': library_model.get_search_history(user_id, limit=10),
        'recently_viewed': library_model.get_recently_viewed(user_id, limit=12),
    }
