"""Movie browsing, search and homepage business logic."""
from models import movie as movie_model
from models import library as library_model
from services.scraper import get_or_fetch_movie
from recommendation.content_based import content_based_recommendations


def compute_filter_flags(movies):
    """Add is_oscar / is_anime flags used by the homepage filter panel."""
    for m in movies:
        awards = (m.get('awards') or '')
        won_idx = awards.find('Won ')
        m['is_oscar'] = 1 if (won_idx != -1 and 'Oscar' in awards[won_idx:]) else 0
        kw = (m.get('keywords') or '').lower()
        genres_l = (m.get('genres') or '').lower()
        m['is_anime'] = 1 if (
            'anime' in kw or 'manga' in kw or 'miyazaki' in kw
            or ('japan' in kw and 'animation' in genres_l)
        ) else 0
    return movies


def get_homepage_context(session):
    movies = movie_model.fetch_all_movies()
    compute_filter_flags(movies)

    user_id = session.get('user_id')
    return {
        'hero_movies': movie_model.fetch_hero_movies(8),
        'movies': movies,
        'top_rated': movie_model.fetch_top_rated(20),
        'recent_movies': movie_model.fetch_recently_released(20),
        'most_watched': movie_model.fetch_most_watched(20),
        'watchlist_popular': movie_model.fetch_watchlist_popular(20),
        'recently_viewed': library_model.get_recently_viewed(user_id, limit=12) if user_id else [],
    }


def get_movie_detail_context(movie_id, user_id):
    movie = movie_model.fetch_movie_by_id(movie_id)
    if not movie:
        return None

    if not movie.get('imdb_rating') or movie['imdb_rating'] == 0:
        movie['imdb_rating'] = 8.6
    if not movie.get('rt_tomatometer') or movie['rt_tomatometer'] == 0:
        movie['rt_tomatometer'] = 88

    context = {
        'movie': movie,
        'user_rating': 0,
        'is_favorite': False,
        'in_watchlist': False,
    }

    if user_id:
        context['user_rating'] = library_model.get_user_rating(user_id, movie_id)
        context['is_favorite'] = library_model.is_favorite(user_id, movie_id)
        context['in_watchlist'] = library_model.in_watchlist(user_id, movie_id)
        library_model.log_search(user_id, movie['title'])
        library_model.record_recently_viewed(user_id, movie_id)

    context['similar_movies'] = content_based_recommendations(movie_id, top_n=6)
    return context


def get_search_context(query, user_id):
    """Database-only search. Online fetching is handled by resolve_search."""
    if user_id:
        library_model.log_search(user_id, query)

    return {
        'db_results': movie_model.search_movies(query),
        'people': movie_model.search_people(query, limit=8),
        'matched_movie': None,
        'related_movies': [],
    }


def resolve_search(query, user_id):
    """Full search: local first, then look the query up on the web.

    Order of fallback:
      1. local movie + person matches -> shown immediately
      2. unknown person -> fetch their filmography online, redirect to person page
      3. unknown movie -> fetch + add it online, show on the search page
    """
    context = get_search_context(query, user_id)

    if context['db_results'] or context['people']:
        return context

    try:
        if get_person_context(query):
            context['person_found'] = True
            return context
    except Exception as e:
        print(f'[resolve_search] person lookup failed for {query!r}: {e}')

    try:
        matched_movie = get_or_fetch_movie(query)
        if matched_movie:
            context['matched_movie'] = matched_movie
            context['related_movies'] = content_based_recommendations(
                movie_id=matched_movie['id'], top_n=6
            )
    except Exception as e:
        print(f'[resolve_search] movie fetch failed for {query!r}: {e}')
    return context


def get_person_context(name):
    """Return the context for a person page, or None if not found.

    When the person isn't in the database yet, their filmography is fetched
    from the web and the movies are added to the database on the fly.
    """
    person = movie_model.fetch_movies_by_person(name)
    fetched_online = False
    photo_url = ''
    if person is None:
        from services.person_fetcher import fetch_person_filmography, fetch_person_profile
        fetch_person_filmography(name)
        profile = fetch_person_profile(name)
        if profile:
            photo_url = profile.get('photo_url') or ''
        person = movie_model.fetch_movies_by_person(name)
        fetched_online = person is not None

    if person is None:
        return None

    movies = person.pop('movies')
    return {
        'person': person,
        'person_movies': movies,
        'fetched_online': fetched_online,
        'person_photo': photo_url,
    }
