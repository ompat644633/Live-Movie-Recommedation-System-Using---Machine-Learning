"""Streaming / OTT availability data-access (cache of TMDB watch providers)."""
from utils.db import get_db_connection


def get_streaming_meta(movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM streaming_movies WHERE movie_id = ?", (movie_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_streaming_providers(movie_id):
    """Return offers with the canonical shape used by the service/template:
    {type, provider_id, provider_name, logo, link, priority}."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM streaming_providers
        WHERE movie_id = ?
        ORDER BY offer_type, display_priority
    """, (movie_id,))
    rows = [
        {
            'type': r['offer_type'],
            'provider_id': r['provider_id'],
            'provider_name': r['provider_name'],
            'logo': r['provider_logo'],
            'link': r['offer_link'],
            'priority': r['display_priority'],
        }
        for r in cursor.fetchall()
    ]
    conn.close()
    return rows


def save_streaming(movie_id, country, tmdb_movie_id, watch_link, offers):
    """Persist a fresh fetch. `offers` is a list of provider dicts."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO streaming_movies (movie_id, tmdb_movie_id, country, tmdb_watch_link, fetched_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(movie_id) DO UPDATE SET
            tmdb_movie_id = excluded.tmdb_movie_id,
            country = excluded.country,
            tmdb_watch_link = excluded.tmdb_watch_link,
            fetched_at = CURRENT_TIMESTAMP
    """, (movie_id, tmdb_movie_id, country, watch_link))

    cursor.execute("DELETE FROM streaming_providers WHERE movie_id = ?", (movie_id,))
    cursor.executemany("""
        INSERT INTO streaming_providers
            (movie_id, country, offer_type, provider_id, provider_name,
             provider_logo, offer_link, display_priority)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        (movie_id, country, o['type'], o['provider_id'], o['provider_name'],
         o['logo'], o['link'], o['priority'])
        for o in offers
    ])

    conn.commit()
    conn.close()


def mark_streaming_unavailable(movie_id, country):
    """Record that no availability was found, so we don't hammer the API."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO streaming_movies (movie_id, country, tmdb_movie_id, tmdb_watch_link, fetched_at)
        VALUES (?, ?, NULL, NULL, CURRENT_TIMESTAMP)
        ON CONFLICT(movie_id) DO UPDATE SET
            country = excluded.country,
            fetched_at = CURRENT_TIMESTAMP
    """, (movie_id, country))
    conn.commit()
    conn.close()
