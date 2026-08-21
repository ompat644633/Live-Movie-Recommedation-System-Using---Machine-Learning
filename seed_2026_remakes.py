import time
import urllib.parse
import requests
from database import get_db_connection

API_KEY = "trilogy"
HEADERS = {'User-Agent': 'Mozilla/5.0'}
DEFAULT_POSTER = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600&auto=format&fit=crop&q=80"
DEFAULT_BANNER = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=1400&auto=format&fit=crop&q=80"

DATA = [
    {
        "title": "The Mummy (2026)",
        "director": "Lee Cronin",
        "writers": "Lee Cronin",
        "cast": "Jack Reynor, Laia Costa, May Calamawy, Verónica Falcón, Natalie Grace",
        "genres": "Horror, Thriller, Adventure",
        "plot": "A gritty reimagining of the classic monster tale. A group unearth an ancient Egyptian tomb and awaken a malevolent mummified entity.",
        "prod": "Warner Bros., New Line Cinema, Blumhouse Productions",
        "release_date": "April 17, 2026",
        "runtime": "110 min",
        "keywords": "the mummy 2026 egypt tomb monster horror blumhouse lee cronin",
        "popularity": 82.0,
        "franchise": "",
    },
    {
        "title": "Resident Evil (2026)",
        "director": "Zach Cregger",
        "writers": "Zach Cregger, Shay Hatten",
        "cast": "Austin Abrams, Zach Cherry, Kali Reis, Paul Walter Hauser",
        "genres": "Action, Horror, Sci-Fi",
        "plot": "A faithful retelling of the survival-horror classic. Raccoon City S.T.A.R.S. operatives infiltrate the Umbrella Corporation's sinister mansion.",
        "prod": "Columbia Pictures, PlayStation Productions",
        "release_date": "September 18, 2026",
        "runtime": "125 min",
        "keywords": "resident evil 2026 umbrella corporation raccoon city zombie survival horror",
        "popularity": 89.0,
        "franchise": "Resident Evil",
    },
    {
        "title": "Street Fighter (2026)",
        "director": "Kitao Sakurai",
        "writers": "Kitao Sakurai, Dalan Musson",
        "cast": "Noah Centineo, Andrew Koji, Callina Liang, Roman Reigns, David Dastmalchian, Jason Momoa",
        "genres": "Action, Martial Arts, Sci-Fi",
        "plot": "Ryu and Ken take on the World Warrior tournament while fighting M. Bison and his Shadaloo organization in a faithful live-action adaptation.",
        "prod": "Paramount Pictures, Legendary Pictures, Capcom",
        "release_date": "October 16, 2026",
        "runtime": "125 min",
        "keywords": "street fighter 2026 ryu ken hadouken m bison capcom fighting",
        "popularity": 85.0,
        "franchise": "Street Fighter",
    },
]


def fetch_omdb(title):
    try:
        url = f"https://www.omdbapi.com/?t={urllib.parse.quote(title)}&apikey={API_KEY}"
        r = requests.get(url, headers=HEADERS, timeout=6)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None


def main():
    conn = get_db_connection()
    cur = conn.cursor()
    for m in DATA:
        cur.execute("SELECT id FROM movies WHERE title = ?", (m['title'],))
        if cur.fetchone():
            print(f"SKIP (exists): {m['title']}")
            continue

        omdb = fetch_omdb(m['title'])
        poster = DEFAULT_POSTER
        imdb_rating = 7.0
        imdb_votes = 50000
        rt = 0
        awards = ''
        imdb_url = f"https://www.imdb.com/find?q={urllib.parse.quote(m['title'])}"
        if omdb and omdb.get('Response') == 'True':
            p = omdb.get('Poster')
            if p and p != 'N/A' and 'image.tmdb.org' not in p:
                poster = p
            if omdb.get('imdbRating') and omdb['imdbRating'] != 'N/A':
                try:
                    imdb_rating = float(omdb['imdbRating'])
                except ValueError:
                    pass
            if omdb.get('imdbVotes') and omdb['imdbVotes'] != 'N/A':
                try:
                    imdb_votes = int(omdb['imdbVotes'].replace(',', ''))
                except ValueError:
                    pass
            for rr in omdb.get('Ratings', []):
                if rr.get('Source') == 'Rotten Tomatoes':
                    v = rr.get('Value', '0%').replace('%', '')
                    if v.isdigit():
                        rt = int(v)
            if omdb.get('Awards') and omdb['Awards'] != 'N/A':
                awards = omdb['Awards']
            if omdb.get('imdbID'):
                imdb_url = f"https://www.imdb.com/title/{omdb['imdbID']}/"

        cur.execute('''
            INSERT OR IGNORE INTO movies (
                title, poster_url, banner_url, release_year, release_date, genres, runtime,
                director, writers, cast, language, country, plot_summary, production_company,
                trailer_url, awards, imdb_rating, imdb_votes, imdb_url, rt_tomatometer,
                rt_audience_score, rt_consensus, rt_url, box_office_opening, box_office_domestic,
                box_office_international, box_office_worldwide, box_office_rank, keywords,
                popularity_score, franchise
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            m['title'], poster, DEFAULT_BANNER, 2026, m['release_date'], m['genres'], m['runtime'],
            m['director'], m['writers'], m['cast'], 'English', 'United States', m['plot'], m['prod'],
            '', awards, imdb_rating, imdb_votes, imdb_url, rt if rt > 0 else 88, 85,
            '', '', '', '', '', '', '', m['keywords'], m['popularity'], m['franchise']
        ))
        conn.commit()
        print(f"ADDED: {m['title']}")
        time.sleep(0.25)

    conn.close()
    print('done')


if __name__ == '__main__':
    main()
