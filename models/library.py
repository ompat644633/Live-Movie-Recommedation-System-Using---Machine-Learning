"""User library data-access: ratings, favorites, watchlist, search history,
recently viewed."""
from utils.db import get_db_connection


def get_user_rating(user_id, movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT rating FROM ratings WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
    row = cursor.fetchone()
    conn.close()
    return row['rating'] if row else 0


def upsert_rating(user_id, movie_id, rating):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO ratings (user_id, movie_id, rating, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id, movie_id) DO UPDATE SET rating = excluded.rating, updated_at = CURRENT_TIMESTAMP
    """, (user_id, movie_id, rating))
    conn.commit()
    conn.close()


def is_favorite(user_id, movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM favorites WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
    row = cursor.fetchone()
    conn.close()
    return row is not None


def toggle_favorite(user_id, movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM favorites WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
    fav = cursor.fetchone()

    if fav:
        cursor.execute("DELETE FROM favorites WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
        is_fav = False
    else:
        cursor.execute("INSERT INTO favorites (user_id, movie_id) VALUES (?, ?)", (user_id, movie_id))
        is_fav = True

    conn.commit()
    conn.close()
    return is_fav


def in_watchlist(user_id, movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM watchlist WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
    row = cursor.fetchone()
    conn.close()
    return row is not None


def toggle_watchlist(user_id, movie_id, status='Plan to Watch'):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM watchlist WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
    w = cursor.fetchone()

    if w:
        cursor.execute("DELETE FROM watchlist WHERE user_id = ? AND movie_id = ?", (user_id, movie_id))
        in_wl = False
    else:
        cursor.execute("INSERT INTO watchlist (user_id, movie_id, status) VALUES (?, ?, ?)",
                       (user_id, movie_id, status))
        in_wl = True

    conn.commit()
    conn.close()
    return in_wl


def log_search(user_id, query):
    conn = get_db_connection()
    conn.cursor().execute("INSERT INTO search_history (user_id, query) VALUES (?, ?)", (user_id, query))
    conn.commit()
    conn.close()


def record_recently_viewed(user_id, movie_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO recently_viewed (user_id, movie_id, viewed_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id, movie_id) DO UPDATE SET viewed_at = CURRENT_TIMESTAMP
    """, (user_id, movie_id))
    conn.commit()
    conn.close()


def get_recently_viewed(user_id, limit=12):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.* FROM movies m
        JOIN recently_viewed rv ON m.id = rv.movie_id
        WHERE rv.user_id = ?
        ORDER BY rv.viewed_at DESC
        LIMIT ?
    """, (user_id, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_favorites(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.* FROM movies m
        JOIN favorites f ON m.id = f.movie_id
        WHERE f.user_id = ? ORDER BY f.created_at DESC
    """, (user_id,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_watchlist(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.*, w.status FROM movies m
        JOIN watchlist w ON m.id = w.movie_id
        WHERE w.user_id = ? ORDER BY w.created_at DESC
    """, (user_id,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_search_history(user_id, limit=10):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT query, searched_at FROM search_history
        WHERE user_id = ? ORDER BY searched_at DESC LIMIT ?
    """, (user_id, limit))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows
