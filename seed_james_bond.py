import time
import urllib.parse
import requests
from database import get_db_connection

API_KEY = "trilogy"
HEADERS = {'User-Agent': 'Mozilla/5.0'}

DEFAULT_POSTER = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=600&auto=format&fit=crop&q=80"
DEFAULT_BANNER = "https://images.unsplash.com/photo-1536440136628-849c177e76a1?w=1400&auto=format&fit=crop&q=80"

BOND_TITLES = [
    "From Russia with Love",
    "Goldfinger",
    "Thunderball",
    "You Only Live Twice",
    "On Her Majesty's Secret Service",
    "Diamonds Are Forever",
    "Live and Let Die",
    "The Man with the Golden Gun",
    "Moonraker",
    "For Your Eyes Only",
    "Octopussy",
    "A View to a Kill",
    "The Living Daylights",
    "Licence to Kill",
    "Die Another Day",
    "Casino Royale 1967",
    "Never Say Never Again",
]


def fetch_omdb(title):
    query = urllib.parse.quote(title)
    url = f"https://www.omdbapi.com/?t={query}&apikey={API_KEY}"
    res = requests.get(url, headers=HEADERS, timeout=6)
    if res.status_code == 200:
        return res.json()
    return None


def build_movie(data):
    year = data.get('Year', '1962')
    release_year = int(year[:4]) if year[:4].isdigit() else 1962
    release_date = data.get('Released')
    if not release_date or release_date == 'N/A':
        release_date = str(release_year)

    imdb_rating = 0.0
    if data.get('imdbRating') and data['imdbRating'] != 'N/A':
        try:
            imdb_rating = float(data['imdbRating'])
        except ValueError:
            imdb_rating = 0.0

    imdb_votes = 0
    if data.get('imdbVotes') and data['imdbVotes'] != 'N/A':
        try:
            imdb_votes = int(data['imdbVotes'].replace(',', ''))
        except ValueError:
            imdb_votes = 0

    rt_tomatometer = 0
    for r in data.get('Ratings', []):
        if r.get('Source') == 'Rotten Tomatoes':
            val = r.get('Value', '0%').replace('%', '')
            if val.isdigit():
                rt_tomatometer = int(val)

    poster = data.get('Poster')
    if not poster or poster == 'N/A' or 'image.tmdb.org' in poster:
        poster = DEFAULT_POSTER

    box_office = data.get('BoxOffice')
    if not box_office or box_office == 'N/A':
        box_office = ''

    def clean(key, default):
        val = data.get(key)
        if val and val != 'N/A':
            return val
        return default

    return {
        'title': data.get('Title'),
        'poster_url': poster,
        'banner_url': DEFAULT_BANNER,
        'release_year': release_year,
        'release_date': release_date,
        'genres': clean('Genre', 'Action, Adventure, Thriller'),
        'runtime': clean('Runtime', '120 min'),
        'director': clean('Director', 'Director'),
        'writers': clean('Writer', 'Screenwriter'),
        'cast': clean('Actors', 'James Bond'),
        'language': clean('Language', 'English'),
        'country': clean('Country', 'United Kingdom'),
        'plot_summary': clean('Plot', f"{data.get('Title')} spy adventure."),
        'production_company': clean('Production', 'Eon Productions'),
        'trailer_url': '',
        'awards': clean('Awards', ''),
        'imdb_rating': imdb_rating if imdb_rating > 0 else 7.5,
        'imdb_votes': imdb_votes if imdb_votes > 0 else 100000,
        'imdb_url': f"https://www.imdb.com/title/{data.get('imdbID', '')}/" if data.get('imdbID') else '',
        'rt_tomatometer': rt_tomatometer if rt_tomatometer > 0 else 85,
        'rt_audience_score': 85,
        'rt_consensus': 'Classic James Bond spy thriller.',
        'rt_url': '',
        'box_office_opening': '',
        'box_office_domestic': box_office,
        'box_office_international': '',
        'box_office_worldwide': '',
        'box_office_rank': '',
        'keywords': f"james bond, 007, mi6, spy, secret agent, {data.get('Title', '').lower()}",
        'popularity_score': 90.0,
        'franchise': 'James Bond',
    }


def main():
    conn = get_db_connection()
    cursor = conn.cursor()
    added = 0
    for title in BOND_TITLES:
        cursor.execute("SELECT id FROM movies WHERE title = ?", (title,))
        if cursor.fetchone():
            print(f"SKIP (exists): {title}")
            continue

        data = fetch_omdb(title)
        if not data or data.get('Response') != 'True':
            print(f"FAIL OMDB: {title}")
            continue

        movie = build_movie(data)
        cursor.execute('''
            INSERT OR IGNORE INTO movies (
                title, poster_url, banner_url, release_year, release_date, genres, runtime,
                director, writers, cast, language, country, plot_summary, production_company,
                trailer_url, awards, imdb_rating, imdb_votes, imdb_url, rt_tomatometer,
                rt_audience_score, rt_consensus, rt_url, box_office_opening, box_office_domestic,
                box_office_international, box_office_worldwide, box_office_rank, keywords,
                popularity_score, franchise
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            movie['title'], movie['poster_url'], movie['banner_url'], movie['release_year'],
            movie['release_date'], movie['genres'], movie['runtime'], movie['director'],
            movie['writers'], movie['cast'], movie['language'], movie['country'],
            movie['plot_summary'], movie['production_company'], movie['trailer_url'],
            movie['awards'], movie['imdb_rating'], movie['imdb_votes'], movie['imdb_url'],
            movie['rt_tomatometer'], movie['rt_audience_score'], movie['rt_consensus'],
            movie['rt_url'], movie['box_office_opening'], movie['box_office_domestic'],
            movie['box_office_international'], movie['box_office_worldwide'], movie['box_office_rank'],
            movie['keywords'], movie['popularity_score'], movie['franchise']
        ))
        conn.commit()
        print(f"ADDED: {movie['title']} ({movie['release_year']})")
        added += 1
        time.sleep(0.25)

    conn.close()
    print(f"\nDone. Added {added} movies.")


if __name__ == '__main__':
    main()
