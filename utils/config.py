"""Central application configuration.

Streaming / "Where to Watch" data:
- By default it is fetched WITHOUT any key via JustWatch's public API.
- If you set a TMDB credential below, TMDB's Watch Providers API is used
  instead (higher-quality title matching). Create a free key at
  https://www.themoviedb.org/settings/api, then either:
    1. set the TMDB_API_KEY environment variable before starting the server, or
    2. paste your key directly below (uncomment and replace).
"""
import os

# --- TMDB (streaming / watch providers) ------------------------------------
# Either credential works (paste the one you have):
#   TMDB_API_KEY        = your v3 "API Key (v3 auth)" e.g. 1a2b3c4d...
#   TMDB_ACCESS_TOKEN   = your v4 "API Read Access Token" e.g. eyJhbGciOiJIUzI1NiJ9...
TMDB_API_KEY = os.environ.get('TMDB_API_KEY', '').strip()
TMDB_ACCESS_TOKEN = os.environ.get('TMDB_ACCESS_TOKEN', '').strip()

# Region whose streaming catalog is displayed (ISO 3166-1 alpha-2).
TMDB_COUNTRY = os.environ.get('TMDB_COUNTRY', 'IN').strip().upper()

TMDB_IMAGE_BASE = 'https://image.tmdb.org/t/p/w92'

# How long cached streaming availability stays valid before re-fetching.
STREAMING_CACHE_HOURS = int(os.environ.get('STREAMING_CACHE_HOURS', '168'))

# Per-request timeout for TMDB API calls (seconds).
STREAMING_TIMEOUT = float(os.environ.get('STREAMING_TIMEOUT', '8'))
