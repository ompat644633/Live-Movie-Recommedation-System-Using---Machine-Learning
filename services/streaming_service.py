"""OTT / streaming availability service backed by the TMDB Watch Providers API.

- Searches TMDB by title (+ year) to resolve the movie.
- Fetches per-region streaming/rental/buy offers.
- Caches results in the database for STREAMING_CACHE_HOURS, so each movie is
  only fetched from TMDB once per cache window.
- Degrades gracefully when no API key is configured or the API is unreachable.
"""
import json
import urllib.parse
import urllib.request
import datetime

from utils.config import (
    TMDB_API_KEY,
    TMDB_ACCESS_TOKEN,
    TMDB_COUNTRY,
    TMDB_IMAGE_BASE,
    STREAMING_CACHE_HOURS,
    STREAMING_TIMEOUT,
)
from models import streaming as streaming_model

COUNTRY_NAMES = {
    'IN': 'India',
    'US': 'United States',
    'GB': 'United Kingdom',
}

_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36',
    'Accept': 'application/json',
}


def _is_configured():
    return bool(TMDB_API_KEY or TMDB_ACCESS_TOKEN)


def _credential_params():
    """Return URL params for a v3 api_key, or None when using a bearer token."""
    return {'api_key': TMDB_API_KEY} if TMDB_API_KEY else None


def _credential_headers():
    """Return extra headers for a v4 bearer token, or an empty dict."""
    if TMDB_ACCESS_TOKEN:
        return {'Authorization': 'Bearer ' + TMDB_ACCESS_TOKEN}
    return {}


def _http_json(url, params=None, extra_headers=None):
    if params:
        url = url + '?' + urllib.parse.urlencode(params)
    headers = dict(_HEADERS)
    headers.update(extra_headers or {})
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=STREAMING_TIMEOUT) as resp:
        return json.loads(resp.read().decode('utf-8'))


def _tmdb_search(title, year=None):
    """Resolve a movie title to a TMDB id (best-effort matching)."""
    params = _credential_params() or {}
    params['query'] = title
    params['language'] = 'en-US'
    if year:
        params['year'] = year
    data = _http_json(
        'https://api.themoviedb.org/3/search/movie', params, _credential_headers()
    )
    results = data.get('results') or []
    if not results:
        return None

    t = (title or '').strip().lower()
    for r in results:
        if (r.get('title') or '').strip().lower() == t:
            return r['id']

    if year:
        for r in results:
            try:
                if int((r.get('release_date') or '')[:4]) == year:
                    return r['id']
            except (ValueError, TypeError):
                continue

    return results[0]['id']


def _tmdb_watch_providers(tmdb_id):
    data = _http_json(
        f'https://api.themoviedb.org/3/movie/{tmdb_id}/watch/providers',
        _credential_params() or {'language': 'en-US'},
        _credential_headers(),
    )
    results = data.get('results') or {}
    return results.get(TMDB_COUNTRY) or {}


def _provider_offers(watch):
    """Flatten TMDB offers into a list of provider dicts for the template."""
    offers = []
    for offer_type in ('flatrate', 'rent', 'buy'):
        for p in watch.get(offer_type) or []:
            offers.append({
                'type': offer_type,
                'provider_id': p.get('provider_id'),
                'provider_name': p.get('provider_name') or 'Unknown platform',
                'logo': (TMDB_IMAGE_BASE + p['logo_path']) if p.get('logo_path') else '',
                'link': watch.get('link') or '',
                'priority': p.get('display_priority', 999),
            })
    return offers


def _is_fresh(meta):
    if not meta:
        return False
    try:
        fetched = datetime.datetime.strptime(meta['fetched_at'], '%Y-%m-%d %H:%M:%S')
    except (TypeError, ValueError):
        return False
    return datetime.datetime.now() - fetched < datetime.timedelta(hours=STREAMING_CACHE_HOURS)


def _build_context(meta, offers, source):
    grouped = {'flatrate': [], 'rent': [], 'buy': []}
    for o in offers:
        grouped.setdefault(o['type'], []).append(o)

    return {
        'status': 'available' if offers else 'not_found',
        'source': source,
        'country': TMDB_COUNTRY,
        'country_name': COUNTRY_NAMES.get(TMDB_COUNTRY, TMDB_COUNTRY),
        'watch_link': (meta or {}).get('tmdb_watch_link') or '',
        'flatrate': grouped['flatrate'],
        'rent': grouped['rent'],
        'buy': grouped['buy'],
        'total': len(offers),
    }


def get_streaming(movie_id, title, release_year=None):
    """Return the OTT availability context for a movie (cached when possible)."""
    meta = streaming_model.get_streaming_meta(movie_id)

    # Fresh cache: serve instantly without hitting TMDB.
    if meta and _is_fresh(meta):
        offers = streaming_model.get_streaming_providers(movie_id)
        return _build_context(meta, offers, 'cached')

    # No key configured: use the keyless JustWatch-backed source instead.
    if not _is_configured():
        from services import justwatch_service
        return justwatch_service.get_streaming(movie_id, title, release_year)

    try:
        tmdb_id = _tmdb_search(title, release_year)
        if not tmdb_id:
            streaming_model.mark_streaming_unavailable(movie_id, TMDB_COUNTRY)
            offers = []
        else:
            watch = _tmdb_watch_providers(tmdb_id)
            offers = _provider_offers(watch)
            streaming_model.save_streaming(
                movie_id, TMDB_COUNTRY, tmdb_id, watch.get('link') or '', offers
            )
        return _build_context(
            {'tmdb_watch_link': offers[0]['link'] if offers else ''}, offers, 'tmdb'
        )
    except Exception:
        # API unreachable or error: fall back to a stale cache if we have one.
        if meta:
            offers = streaming_model.get_streaming_providers(movie_id)
            return _build_context(meta, offers, 'cached')
        return {
            'status': 'error',
            'source': 'none',
            'country': TMDB_COUNTRY,
            'country_name': COUNTRY_NAMES.get(TMDB_COUNTRY, TMDB_COUNTRY),
            'watch_link': '',
            'flatrate': [], 'rent': [], 'buy': [],
            'total': 0,
        }
