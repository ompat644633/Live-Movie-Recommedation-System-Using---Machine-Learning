"""Fetch a person's filmography from the web when they aren't in the database.

Pipeline (all keyless, public pages/endpoints):
1. Search TMDB's person search page for the person -> /person/{id}-{slug}.
2. Load their movie credits from TMDB's remote credits endpoint.
3. For each credit, ``get_or_fetch_movie`` pulls full metadata (OMDB) and
   inserts it into the local database with all required columns.
"""
import datetime
import html
import re
import time
import urllib.parse
import urllib.request

import requests
from bs4 import BeautifulSoup

from utils.db import get_db_connection
from services.scraper import get_or_fetch_movie, HEADERS

TMDB_WEB = 'https://www.themoviedb.org'

# Crew jobs (from TMDB credits) that map onto the project's taxonomy.
_DIRECTOR_JOBS = {'Director', 'Co-Director', 'Director of Photography'}
_WRITER_JOBS = {
    'Writer', 'Screenplay', 'Story', 'Novel', 'Original Story', 'Screenwriter',
    'Teleplay', 'Comic Book', 'Original Film Writer',
}
_ACTOR_JOBS = {'Actor', 'Voice', 'Self'}

# Director/Writer credits take priority over walk-on appearances (docs, cameos).
_ROLE_RANK = {'Director': 0, 'Writer': 1, 'Actor': 2}

# Upper bound on how many credits get fetched/added per person.
DEFAULT_LIMIT = 10

# In-process cache so we don't re-scrape TMDB for the same person repeatedly.
_filmography_cache = {}
_filmography_at = {}
_FILMOGRAPHY_TTL = datetime.timedelta(hours=6)


def _http_get(url):
    res = requests.get(url, headers=HEADERS, timeout=10)
    res.raise_for_status()
    return res.text


def search_person_slug(name):
    """Resolve a person name to a TMDB slug like '12453-wong-kar-wai'.

    Returns None when the network lookup fails or nothing is found.
    """
    query = urllib.parse.quote(name.strip())
    url = f'{TMDB_WEB}/search/person?query={query}'
    try:
        page = _http_get(url)
    except Exception as e:
        print(f'[person_fetcher] person search failed: {e}')
        return None

    # Prefer the top result inside the people search-results container
    # (the first /person/ link on the page can be a sidebar recommendation).
    soup = BeautifulSoup(page, 'html.parser')
    results = soup.select_one('.search_results.person')
    if results:
        for a in results.select('a[href^="/person/"]'):
            href = a.get('href') or ''
            m = re.fullmatch(r'/person/(\d+(?:-[a-z0-9-]+)?)', href)
            if m:
                return m.group(1)

    match = re.search(r'/person/(\d+[a-z0-9-]*)', page)
    return match.group(1) if match else None


def parse_credits(html_text):
    """Parse TMDB remote-credits HTML into [{title, year, role}]."""
    soup = BeautifulSoup(html_text, 'html.parser')
    credits = []
    for tr in soup.select('tr'):
        year_td = tr.select_one('td.year')
        link = tr.select_one('a.tooltip[href^="/movie/"]')
        if not year_td or not link:
            continue
        title_el = link.select_one('bdi')
        title = html.unescape(
            title_el.get_text(strip=True) if title_el else link.get_text(strip=True)
        )
        if not title:
            continue

        role_span = tr.select_one('span.role')
        char_span = tr.select_one('span.character')
        if role_span:
            job = role_span.get_text(strip=True)
            if job in _DIRECTOR_JOBS:
                role = 'Director'
            elif job in _WRITER_JOBS:
                role = 'Writer'
            elif job in _ACTOR_JOBS:
                role = 'Actor'
            else:
                # Producer, camera, composer, ... not tracked by this project.
                continue
        elif char_span:
            role = 'Actor'
        else:
            continue

        try:
            year = int(year_td.get_text(strip=True))
        except (TypeError, ValueError):
            year = None

        credits.append({'title': title, 'year': year, 'role': role, 'rank': _ROLE_RANK[role]})

    # Deduplicate by normalized title, keeping the first (most prominent) credit.
    seen = set()
    unique = []
    for c in credits:
        key = c['title'].casefold()
        if key in seen:
            continue
        seen.add(key)
        unique.append(c)
    return unique


def fetch_person_filmography(name, limit=DEFAULT_LIMIT, with_rt_scrape=False):
    """Add a person's movies to the DB and return the list of movies found."""
    key = name.strip().casefold()
    now = datetime.datetime.now()
    cached = _filmography_cache.get(key)
    if cached is not None and _filmography_at.get(key) and now - _filmography_at[key] < _FILMOGRAPHY_TTL:
        return cached

    slug = search_person_slug(name)
    if not slug:
        _filmography_cache[key] = None
        _filmography_at[key] = now
        return None

    url = (f'{TMDB_WEB}/person/{slug}/remote/credits'
           f'?credit_media_type=movie&credit_department=')
    try:
        page = _http_get(url)
    except Exception as e:
        print(f'[person_fetcher] credits fetch failed: {e}')
        _filmography_cache[key] = None
        _filmography_at[key] = now
        return None
    credits = parse_credits(page)
    if not credits:
        _filmography_cache[key] = None
        _filmography_at[key] = now
        return None

    # Own films (Director/Writer) first, then appearances; newest first within each.
    credits.sort(key=lambda c: (c['rank'], -(c['year'] or 0)))
    credits = credits[:limit]

    movies = []
    for credit in credits:
        try:
            movie = get_or_fetch_movie(credit['title'], with_rt_scrape=with_rt_scrape)
        except Exception as e:
            print(f'[person_fetcher] failed for "{credit["title"]}": {e}')
            movie = None
        if not movie:
            continue
        movies.append(movie)
        time.sleep(0.3)

    if not movies:
        _filmography_cache[key] = None
        _filmography_at[key] = now
        return None

    # Make the freshly added directors/actors visible to people search.
    from models import movie as movie_model
    movie_model.invalidate_people_index()

    _filmography_cache[key] = movies
    _filmography_at[key] = now
    return movies


def fetch_person_profile(name):
    """Basic profile info (id, name, photo) for a person page, or None."""
    try:
        slug = search_person_slug(name)
    except Exception:
        slug = None
    if not slug:
        return None
    try:
        page = _http_get(f'{TMDB_WEB}/person/{slug}')
    except Exception:
        return None
    soup = BeautifulSoup(page, 'html.parser')
    title_el = soup.select_one('title')
    photo_el = soup.select_one('img.profile') or soup.select_one('.profile img')
    photo_url = ''
    if photo_el:
        src = photo_el.get('src') or ''
        if src.startswith('//'):
            src = 'https:' + src
        elif src.startswith('/'):
            src = TMDB_WEB + src
        photo_url = src
    full_name = name.strip()
    if title_el:
        t = re.split(r'\s*[—–|-]\s*(?:The Movie Database.*)?$', title_el.get_text(strip=True))[0].strip()
        if t:
            full_name = t
    return {
        'tmdb_id': slug.split('-', 1)[0],
        'name': full_name,
        'photo_url': photo_url,
    }
