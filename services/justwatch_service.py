"""OTT / streaming availability backed by JustWatch's public GraphQL API.

No API key required. Used automatically when no TMDB key is configured
(see services/streaming_service.get_streaming).

Implementation notes:
- Search + offers come from the same ``searchTitles`` query the justwatch.com
  search bar uses (extracted from its public JS bundle).
- Provider names/logos come from the ``packages`` query (also public).
- Results are cached in the database via models.streaming, the same cache used
  by the TMDB-backed path, so a movie is only fetched once per cache window.
"""
import datetime
import json
import urllib.parse
import urllib.request

from utils.config import (
    TMDB_COUNTRY,
    STREAMING_CACHE_HOURS,
    STREAMING_TIMEOUT,
)
from models import streaming as streaming_model

JW_API = 'https://apis.justwatch.com/graphql'
JW_WEB = 'https://www.justwatch.com'
JW_ICON_BASE = 'https://images.justwatch.com'

COUNTRY_NAMES = {
    'IN': 'India',
    'US': 'United States',
    'GB': 'United Kingdom',
}

# Offer types mapped from JustWatch monetization enum -> template group.
_TYPE_MAP = {'FLATRATE': 'flatrate', 'RENT': 'rent', 'BUY': 'buy'}

# Child packages that are just duplicates of a parent listing.
_PARENT_PACKAGE = {'pva': 'prv', 'nfk': 'nfx'}

_PRESENTATION_RANK = {'4K': 3, 'HD': 2, 'SD': 1}

_HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
        '(KHTML, like Gecko) Chrome/120.0 Safari/537.36'
    ),
    'Accept': 'application/json',
    'Content-Type': 'application/json',
    'Accept-Language': 'en-IN,en;q=0.9',
    'Origin': JW_WEB,
    'Referer': JW_WEB + '/',
}

_SEARCH_QUERY = """
query GetSearchResults($country: Country!, $language: Language!, $first: Int!, $searchQuery: String, $location: String!) {
  searchTitles(country: $country, first: $first, filter: { searchQuery: $searchQuery, includeTitlesWithoutUrl: true }, source: $location) {
    edges { node {
      __typename id objectType objectId
      content(country: $country, language: $language) { fullPath title originalReleaseYear posterUrl }
      offers(country: $country, platform: WEB, filter: { preAffiliate: true }) {
        monetizationType
        presentationType
        standardWebURL
        preAffiliatedStandardWebURL
        package { id packageId shortName }
        id
      }
    } }
  }
}
"""

_PACKAGES_QUERY = """
query GetConstantPackages($platform: Platform = WEB, $country: Country!) {
  packages(country: $country, platform: $platform, includeAddons: true) {
    id clearName packageId shortName icon monetizationTypes
  }
}
"""

# In-memory provider catalog cache (shortName -> info), refreshed per TTL.
_catalog = None
_catalog_at = None
CATALOG_TTL = datetime.timedelta(hours=24)


def _gql(query, variables):
    body = json.dumps({
        'variables': variables,
        'query': query,
    }).encode('utf-8')
    req = urllib.request.Request(JW_API, data=body, headers=_HEADERS)
    with urllib.request.urlopen(req, timeout=STREAMING_TIMEOUT) as resp:
        data = json.loads(resp.read().decode('utf-8'))
    if 'errors' in data:
        raise RuntimeError('JustWatch GraphQL error: ' +
                           data['errors'][0].get('message', 'unknown'))
    return data.get('data') or {}


def _icon_url(icon):
    """Turn '/icon/{id}/{profile}/{slug}.{format}' into a usable image URL."""
    if not icon:
        return ''
    return JW_ICON_BASE + icon.replace('{profile}', 's100').replace('{format}', 'png')


def _load_catalog():
    """Fetch the provider catalog for TMDB_COUNTRY, cached in-memory."""
    global _catalog, _catalog_at
    now = datetime.datetime.now()
    if _catalog is not None and _catalog_at and now - _catalog_at < CATALOG_TTL:
        return _catalog
    data = _gql(_PACKAGES_QUERY, {'country': TMDB_COUNTRY, 'platform': 'WEB'})
    catalog = {}
    for p in data.get('packages') or []:
        short = (p.get('shortName') or '').strip()
        if not short:
            continue
        catalog[short] = {
            'clear_name': p.get('clearName') or short,
            'icon': _icon_url(p.get('icon')),
        }
    _catalog = catalog
    _catalog_at = now
    return catalog


def _provider_name(short_name, catalog):
    parent = _PARENT_PACKAGE.get(short_name, short_name)
    return (catalog.get(parent) or {}).get('clear_name') or short_name


def _search(title, year=None):
    """Resolve a title to its JustWatch node (with offers)."""
    data = _gql(_SEARCH_QUERY, {
        'country': TMDB_COUNTRY,
        'language': 'en',
        'first': 10,
        'searchQuery': title,
        'location': 'SearchPage',
    })
    edges = (data.get('searchTitles') or {}).get('edges') or []
    if not edges:
        return None

    want = (title or '').strip().lower()
    results = []
    for e in edges:
        node = e.get('node') or {}
        content = node.get('content') or {}
        node_title = (content.get('title') or '').strip().lower()
        release_year = content.get('originalReleaseYear')
        results.append((node, content, node_title, release_year))

    # 1) exact title match (case-insensitive)
    for node, content, node_title, _y in results:
        if node_title == want:
            return node
    # 2) same year (with exact-ish title containing)
    if year:
        for node, content, node_title, release_year in results:
            if node_title and node_title in want and release_year == year:
                return node
            if want and want in node_title and release_year == year:
                return node
    # 3) best-effort: first result
    return results[0][0]


def _node_to_offers(node):
    """Flatten + dedupe JustWatch offers into provider dicts for the template."""
    catalog = _load_catalog()
    offers = []
    seen = {}

    for off in node.get('offers') or []:
        offer_type = _TYPE_MAP.get(off.get('monetizationType'))
        if not offer_type:
            continue
        package = off.get('package') or {}
        short = package.get('shortName') or ''
        if not short:
            continue
        parent = _PARENT_PACKAGE.get(short, short)
        key = (offer_type, parent)

        presentation = (off.get('presentationType') or '').upper()
        rank = _PRESENTATION_RANK.get(presentation, 0)

        prev = seen.get(key)
        if prev is not None and prev['_rank'] >= rank:
            continue

        link = off.get('standardWebURL') or off.get('preAffiliatedStandardWebURL') or ''
        seen[key] = {
            '_rank': rank,
            'type': offer_type,
            'provider_id': parent,
            'provider_name': _provider_name(short, catalog),
            'logo': (catalog.get(parent) or {}).get('icon', ''),
            'link': link,
            'priority': 0,
        }

    # Preserve the relevance order JustWatch returned, dedupe by (type, parent).
    ordered = []
    for off in node.get('offers') or []:
        offer_type = _TYPE_MAP.get(off.get('monetizationType'))
        package = off.get('package') or {}
        short = package.get('shortName') or ''
        parent = _PARENT_PACKAGE.get(short, short)
        if not offer_type or not short:
            continue
        entry = seen.get((offer_type, parent))
        if entry is None or entry in ordered:
            continue
        ordered.append(entry)

    for i, entry in enumerate(ordered):
        entry['priority'] = i
    offers = [dict(entry) for entry in ordered]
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
    """JustWatch-backed availability lookup (same shape as TMDB path)."""
    meta = streaming_model.get_streaming_meta(movie_id)

    if meta and _is_fresh(meta):
        offers = streaming_model.get_streaming_providers(movie_id)
        return _build_context(meta, offers, 'cached')

    try:
        node = _search(title, release_year)
        if node is None:
            streaming_model.mark_streaming_unavailable(movie_id, TMDB_COUNTRY)
            offers = []
        else:
            offers = _node_to_offers(node)
            content = node.get('content') or {}
            path = content.get('fullPath') or ''
            page_link = (JW_WEB + path) if path else ''
            streaming_model.save_streaming(
                movie_id, TMDB_COUNTRY, node.get('objectId'), page_link, offers
            )
        return _build_context({'tmdb_watch_link': offers[0]['link'] if offers else ''}, offers, 'justwatch')
    except Exception:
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
