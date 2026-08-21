"""Backward-compatible re-export of the live data scraper.

The real implementation lives in `services.scraper`.
"""
from services.scraper import (  # noqa: F401
    get_or_fetch_movie,
    fetch_live_omdb_data,
    fetch_live_rt_scrape,
    get_trailer_url,
    search_youtube_trailer,
)
