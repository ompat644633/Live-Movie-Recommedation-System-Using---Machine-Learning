import sqlite3
import os
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'movie_recommendation.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Movies Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT UNIQUE NOT NULL,
        poster_url TEXT NOT NULL,
        banner_url TEXT,
        release_year INTEGER,
        release_date TEXT,
        genres TEXT,
        runtime TEXT,
        director TEXT,
        writers TEXT,
        cast TEXT,
        language TEXT,
        country TEXT,
        plot_summary TEXT,
        production_company TEXT,
        trailer_url TEXT,
        awards TEXT,
        imdb_rating REAL DEFAULT 0.0,
        imdb_votes INTEGER DEFAULT 0,
        imdb_url TEXT,
        rt_tomatometer INTEGER DEFAULT 0,
        rt_audience_score INTEGER DEFAULT 0,
        rt_consensus TEXT,
        rt_url TEXT,
        box_office_opening TEXT,
        box_office_domestic TEXT,
        box_office_international TEXT,
        box_office_worldwide TEXT,
        box_office_rank TEXT,
        keywords TEXT,
        popularity_score REAL DEFAULT 0.0,
        franchise TEXT DEFAULT ''
    )
    ''')

    # Ratings Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ratings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        rating INTEGER CHECK(rating >= 1 AND rating <= 5),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (movie_id) REFERENCES movies (id),
        UNIQUE(user_id, movie_id)
    )
    ''')

    # Favorites Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (movie_id) REFERENCES movies (id),
        UNIQUE(user_id, movie_id)
    )
    ''')

    # Watchlist Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS watchlist (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        status TEXT DEFAULT 'Plan to Watch',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (movie_id) REFERENCES movies (id),
        UNIQUE(user_id, movie_id)
    )
    ''')

    # Search History Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS search_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        query TEXT NOT NULL,
        searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Recommendation History Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recommendation_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        algorithm TEXT NOT NULL,
        score REAL,
        generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (movie_id) REFERENCES movies (id)
    )
    ''')

    # Recently Viewed Table (maintains each user's viewing history)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS recently_viewed (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        movie_id INTEGER NOT NULL,
        viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (movie_id) REFERENCES movies (id),
        UNIQUE(user_id, movie_id)
    )
    ''')

    # Streaming / OTT availability (per-movie fetch metadata, cached from TMDB)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS streaming_movies (
        movie_id INTEGER PRIMARY KEY,
        tmdb_movie_id INTEGER,
        country TEXT NOT NULL DEFAULT 'IN',
        tmdb_watch_link TEXT,
        fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (movie_id) REFERENCES movies (id)
    )
    ''')

    # Streaming providers/offers per movie (flatrate = subscription, rent, buy)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS streaming_providers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        movie_id INTEGER NOT NULL,
        country TEXT NOT NULL DEFAULT 'IN',
        offer_type TEXT NOT NULL,
        provider_id INTEGER,
        provider_name TEXT,
        provider_logo TEXT,
        offer_link TEXT,
        display_priority INTEGER DEFAULT 999,
        FOREIGN KEY (movie_id) REFERENCES movies (id),
        UNIQUE(movie_id, country, offer_type, provider_id)
    )
    ''')

    # Create Default Admin Account if not exists
    cursor.execute('SELECT * FROM users WHERE username = ?', ('admin',))
    if not cursor.fetchone():
        admin_pass = generate_password_hash('admin123')
        cursor.execute(
            'INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)',
            ('admin', 'admin@movierec.com', admin_pass, 'admin')
        )
        print("Default admin created (admin / admin123)")

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == '__main__':
    init_db()
