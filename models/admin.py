"""Admin data-access queries."""
from utils.db import get_db_connection


def get_admin_context():
    conn = get_db_connection()
    cursor = conn.cursor()

    stats = {}
    for key, table in [('total_users', 'users'), ('total_movies', 'movies'),
                       ('total_ratings', 'ratings'), ('total_searches', 'search_history')]:
        cursor.execute(f"SELECT COUNT(*) as cnt FROM {table}")
        stats[key] = cursor.fetchone()['cnt']

    users = [dict(r) for r in cursor.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()]
    movies = [dict(r) for r in cursor.execute("SELECT * FROM movies ORDER BY popularity_score DESC").fetchall()]

    conn.close()
    return stats, users, movies
