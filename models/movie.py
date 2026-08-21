"""Movie data-access queries."""
import re
import time
import unicodedata

from utils.db import get_db_connection


def _rows(sql, params=()):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def fetch_all_movies():
    return _rows("SELECT * FROM movies ORDER BY release_year DESC, id DESC")


def fetch_hero_movies(limit=8):
    return _rows("SELECT * FROM movies ORDER BY release_year DESC, id DESC LIMIT ?", (limit,))


def fetch_top_rated(limit=20):
    return _rows("""
        SELECT * FROM movies
        WHERE imdb_votes > 0
        ORDER BY imdb_rating DESC, imdb_votes DESC
        LIMIT ?
    """, (limit,))


def fetch_recently_released(limit=20):
    return _rows("SELECT * FROM movies ORDER BY release_year DESC, id DESC LIMIT ?", (limit,))


def fetch_most_watched(limit=20):
    return _rows("""
        SELECT * FROM movies
        WHERE imdb_votes > 0
        ORDER BY imdb_votes DESC, imdb_rating DESC
        LIMIT ?
    """, (limit,))


def fetch_watchlist_popular(limit=20):
    return _rows("""
        SELECT m.*, COUNT(w.id) AS watchlist_count
        FROM movies m
        LEFT JOIN watchlist w ON m.id = w.movie_id
        GROUP BY m.id
        ORDER BY watchlist_count DESC, m.popularity_score DESC, m.imdb_votes DESC
        LIMIT ?
    """, (limit,))


def fetch_movie_by_id(movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM movies WHERE id = ?", (movie_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def search_movies(query):
    return _rows("""
        SELECT * FROM movies
        WHERE title LIKE ? OR keywords LIKE ?
        ORDER BY release_year ASC, id ASC
    """, (f"%{query}%", f"%{query}%"))


def api_search_movies(query, limit=6):
    return _rows("""
        SELECT id, title, poster_url, release_year, imdb_rating,
               rt_tomatometer, genres
        FROM movies
        WHERE title LIKE ? OR genres LIKE ? OR keywords LIKE ?
        LIMIT ?
    """, (f"%{query}%", f"%{query}%", f"%{query}%", limit))


# ---------------------------------------------------------------------------
# People (director / writer / actor) search
# ---------------------------------------------------------------------------
_PERSON_PAREN = re.compile(r'\(.*?\)')
_ROLE_FIELDS = (('director', 'Director'), ('writers', 'Writer'), ('cast', 'Actor'))

# Placeholder / junk names sometimes left by scrapers.
_PLACEHOLDER_NAMES = {
    'none', 'n/a', 'na', 'unknown', 'various', 'tba', 'null', 'unnamed',
    'uncredited', 'not available', 'additional voices', 'unnamed actor',
    'to be announced',
}

_people_index_cache = None
_people_index_at = 0.0
_PEOPLE_INDEX_TTL = 60.0


def _clean_person_name(raw):
    name = _PERSON_PAREN.sub('', raw or '').strip()
    return name


def _normalize_key(s):
    """Lowercase and strip diacritics so 'Almodóvar' matches 'Almodovar'."""
    s = unicodedata.normalize('NFKD', s or '')
    return ''.join(ch for ch in s if not unicodedata.combining(ch)).casefold().strip()


def _build_people_index():
    """Build {normalized_name: person} once per process (refreshed every 60s).

    A person is anyone mentioned in the director / writers / cast columns.
    Each entry carries the person's roles and every movie they appear in
    (with the specific role for that movie).
    """
    global _people_index_cache, _people_index_at
    now = time.time()
    if _people_index_cache is not None and now - _people_index_at < _PEOPLE_INDEX_TTL:
        return _people_index_cache

    index = {}
    for m in fetch_all_movies():
        for field, role in _ROLE_FIELDS:
            for part in (_clean_person_name(m.get(field)) or '').split(','):
                name = part.strip()
                if not name or len(name) < 2 or name.casefold() in _PLACEHOLDER_NAMES:
                    continue
                person = index.setdefault(_normalize_key(name), {
                    'name': name,
                    'roles': set(),
                    'movies': [],
                })
                person['roles'].add(role)
                person['movies'].append({
                    'id': m['id'],
                    'title': m['title'],
                    'poster_url': m['poster_url'],
                    'release_year': m['release_year'],
                    'imdb_rating': m['imdb_rating'],
                    'rt_tomatometer': m['rt_tomatometer'],
                    'genres': m['genres'],
                    'role': role,
                })

    _people_index_cache = index
    _people_index_at = now
    return index


def invalidate_people_index():
    """Force the people index to rebuild on the next lookup.

    Call after inserting new movies (e.g. fetched from the web) so freshly
    added directors/actors are immediately searchable.
    """
    global _people_index_cache, _people_index_at
    _people_index_cache = None
    _people_index_at = 0.0


def _person_payload(person, movies=None):
    return {
        'name': person['name'],
        'roles': sorted(person['roles']),
        'movie_count': len(person['movies']),
        'movies': movies if movies is not None else person['movies'],
    }


def search_people(query, limit=8):
    """Find people whose name matches the query, ranked by movie count."""
    query = (query or '').strip()
    if not query:
        return []
    want = _normalize_key(query)
    index = _build_people_index()

    def score(norm_name):
        if norm_name == want:
            return 3
        if want in norm_name:
            return 2
        if norm_name in want:
            return 1
        return 0

    matches = []
    for norm, person in index.items():
        s = score(norm)
        if s == 0:
            continue
        matches.append((s, -len(person['movies']), person['name'].casefold(), person))

    matches.sort(key=lambda t: (t[0], t[1], t[2]))
    return [_person_payload(p) for _s, _n, _x, p in matches[:limit]]


def fetch_movies_by_person(name):
    """Return a person payload (with all their movies) or None."""
    if not name:
        return None
    want = _normalize_key(name)
    index = _build_people_index()
    person = index.get(want)
    if person is None:
        for norm, p in index.items():
            if want in norm or norm in want:
                person = p
                break
    if person is None:
        return None
    movies = sorted(person['movies'], key=lambda m: (m['release_year'] or 0), reverse=True)
    return _person_payload(person, movies=movies)


def api_search_people(query, limit=4):
    """Lightweight person payloads for the navbar autocomplete dropdown."""
    return [{
        'name': p['name'],
        'role_label': ', '.join(p['roles']),
        'movie_count': p['movie_count'],
    } for p in search_people(query, limit=limit)]
