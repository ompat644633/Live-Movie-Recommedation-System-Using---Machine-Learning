"""Backfill OTT/streaming availability for every movie in the database.

Usage:
    python backfill_streaming.py

Works out of the box using JustWatch's public API. If a TMDB key is set
(utils/config.py / TMDB_API_KEY env var) TMDB is used instead. Movies already
cached are skipped. Slow-ish on purpose to respect rate limits.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.config import TMDB_COUNTRY
from models import movie as movie_model
from services import streaming_service


def main():
    movies = movie_model.fetch_all_movies()
    total = len(movies)
    print(f"Backfilling streaming availability for {total} movies "
          f"(region: {TMDB_COUNTRY})...")

    done = 0
    found = 0
    for m in movies:
        ctx = streaming_service.get_streaming(
            m['id'], m['title'], m.get('release_year')
        )
        status = ctx.get('status', 'error')
        n = ctx.get('total', 0)
        if n:
            found += 1
        print(f"[{done + 1}/{total}] {m['title']} ({m.get('release_year')}) "
              f"-> {status} ({n} offers)")
        done += 1
        time.sleep(0.4)

    print(f"\nDone. {found}/{total} movies have availability in {TMDB_COUNTRY}.")


if __name__ == '__main__':
    main()
