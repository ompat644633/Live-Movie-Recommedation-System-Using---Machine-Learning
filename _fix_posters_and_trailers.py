"""
Fix all movie posters using OMDB API and update trailer embed format.
"""
import sqlite3
import urllib.request
import urllib.parse
import json
import os
import time

DB_PATH = os.path.join(os.path.dirname(__file__), 'movie_recommendation.db')
conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("SELECT id, title, poster_url, trailer_url FROM movies ORDER BY id")
movies = [dict(r) for r in cursor.fetchall()]

print(f"Total movies to fix: {len(movies)}")

# Known correct YouTube trailer video IDs for popular movies
YOUTUBE_TRAILERS = {
    "Interstellar": "zSWdZVtXT7E",
    "Inception": "YoHD9XEInc0",
    "The Dark Knight": "EXeTwQWrcwY",
    "Oppenheimer": "uYPbbksJxIg",
    "Dune: Part Two": "Way9Dexny3w",
    "The Martian": "ej3ioOneTy8",
    "Gravity": "OiTiKOy59o4",
    "Arrival": "tFMo3UJ4B4g",
    "Avatar: The Way of Water": "d9MyW72ELq0",
    "Spider-Man: Across the Spider-Verse": "shW9i6k8cB0",
    "Avengers: Endgame": "TcMBFSGVi1c",
    "Titanic": "2e-eXJ6HgkQ",
    "The Matrix": "vKQi3bBA1y8",
    "Gladiator": "P5ieIbInFpg",
    "Fight Club": "6JXu5wP4xmA",
    "Pulp Fiction": "s7EdQ4FqbhY",
    "Top Gun: Maverick": "giXco2jaZ_4",
    "Joker": "zAGVQLHvwOY",
    "Parasite": "5xH0HfJHsaY",
    "Everything Everywhere All at Once": "wxN1T1uxQ2g",
    "Tenet": "LdOM0x0XD2U",
    "Avengers: Infinity War": "6ZfuNTqbHE8",
    "Spider-Man: No Way Home": "JfVOs4VSpmA",
    "Iron Man": "8ugaeA-nMTc",
    "Batman Begins": "neY2xVmOfUM",
    "The Dark Knight Rises": "g8evyE9TuYk",
    "Harry Potter and the Sorcerer's Stone": "VyHV0BRMYEA",
    "The Lord of the Rings: The Fellowship of the Ring": "V75dMMIW2B4",
    "Star Wars: The Force Awakens": "sGbxmsDFVnE",
    "Mad Max: Fury Road": "hEJnMQG9ev8",
    "The Shawshank Redemption": "6hB3S9bIaco",
    "Forrest Gump": "bLvqoHBptjg",
    "Schindler's List": "gG22XNhtnoY",
    "The Green Mile": "Ki4haTkU4mU",
    "Good Will Hunting": "PaZVjZEFkRs",
    "A Beautiful Mind": "WFJgUm7iOKw",
    "Pursuit of Happyness": "89Kq8SDyvZA",
    "Dead Poets Society": "ye8t0o2w7D8",
    "Goodfellas": "2ilzidi_J8Q",
    "The Departed": "iojhqm0JTW4",
    "There Will Be Blood": "CONFIG1wQ0k",
    "No Country for Old Men": "38A__x7qSXU",
    "The Social Network": "lB95KLmpLR4",
    "12 Years a Slave": "z02Ie8wKKRg",
    "Moonlight": "9NJj12tJzqc",
    "The Shape of Water": "XFYWazblaUA",
    "Roma": "6BS27ngZtxg",
    "Nomadland": "6sxCFZ8_d84",
    "The Father": "4TZb7YfK-JI",
    "Promising Young Woman": "7i5kiFDunk8",
    "Get Out": "DzfpyUB60YY",
    "Us": "hNCmbR4C-7Q",
    "A Quiet Place": "WR7cc5t7tv8",
    "Hereditary": "V6wWKNij_1M",
    "Midsommar": "1Vnghdsjmd0",
    "The Witch": "iQXmlf3Sefg",
    "Gone Girl": "2-_-1nJf8Vg",
    "The Silence of the Lambs": "W6GDil0rGls",
    "Zodiac": "yN2G8Hm4N-8",
    "Prisoners": "bpXfcTF6iVk",
    "Nightcrawler": "uOwfzRkJFzI",
    "The Girl with the Dragon Tattoo": "DqQe3OrsMKI",
    "Black Swan": "5jaI1XOB-bs",
    "Shutter Island": "v8yrZSkKxTA",
    "Toy Story": "NySZR3R9Tcs",
    "Finding Nemo": "2zLkasScy7A",
    "The Lion King": "7TavVZMewpY",
    "Shrek": "CwXOrWvPBPk",
    "How to Train Your Dragon": "oKiYuL_f1tE",
    "Coco": "Ga6RYPFjJ5w",
    "Up": "2q4GtwxQjLg",
    "Inside Out": "yRUAzGQ3nSY",
    "Spirited Away": "ByXuk9QqQkk",
    "My Neighbor Totoro": "92a7Hj0ijLs",
    "The Notebook": "FC6biTjEyZw",
    "Pride and Prejudice": "1dYv5wUoWx0",
    "Before Sunrise": "6MUcuqbG2PY",
    "Love Actually": "fOS-HMiVejo",
    "When Harry Met Sally": "Vmz2P8X1Uz8",
    "Saving Private Ryan": "zwhP5b4tD6g",
    "Dunkirk": "F-eMt3S8sWw",
    "1917": "YqNYrYUiMfg",
    "Apocalypse Now": "FTjGCAux1xI",
    "Full Metal Jacket": "x9f6JaaX7Wg",
    "The Godfather": "sY1S34973zA",
    "The Godfather Part II": "9O1Iy9od7-A",
    "Scarface": "7pQQHnqBa2E",
    "Heat": "0xbBLGhgdVc",
    "L.A. Confidential": "aRPGaTfLXHQ",
    "The Irishman": "WHXxVmeGQUc",
    "Casino": "uW7Kk5L3DYo",
    "City of God": "dcUOO4Itgmw",
    "Oldboy": "249LJYLR5FE",
    "Bohemian Rhapsody": "mP0VHJYFOAU",
    "Rocketman": "S3vO8E4e9rA",
    "Elvis": "wBDLRvjHVOY",
    "Amadeus": "u0zW_WpPL4Y",
    "Dune": "8g18jFHClXk",
    "Blade Runner 2049": "gCcx85zbxz4",
    "Star Wars: The Empire Strikes Back": "JNwNXF9Y6kY",
    "Star Wars: A New Hope": "1g3_CFmnU7s",
    "Star Wars: Return of the Jedi": "5UfA_aGBM9c",
    "Back to the Future": "qvsgGtivCgs",
    "E.T. the Extra-Terrestrial": "qYAETtIIClk",
    "Jurassic Park": "QWBKEmWWL38",
    "The Terminator": "k64P4l2Wmeg",
    "Terminator 2: Judgment Day": "CRRlbK5w8AE",
    "Alien": "LjLamj-b0I8",
    "Prometheus": "36wdgZ5RWHU",
    "Ex Machina": "EoQuVnKhxaM",
    "The Fifth Element": "fQ9RqgcR24g",
    "District 9": "Dq6g1E9NQ8w",
    "2001: A Space Odyssey": "oR_e9y-bka0",
    "WALL-E": "8-_9n5DtKOc",
    "Her": "dJTU48_yghs",
    "Moon": "twuScTcDP_Q",
    "The Grand Budapest Hotel": "1Fg5iWmQjwk",
    "Superbad": "4eaZ_FinZYg",
    "The Hangover": "tcdUhdOlz4Y",
    "The Big Lebowski": "cd-go1UrVUo",
    "Monty Python and the Holy Grail": "LG1PlkURjxE",
    "Airplane!": "8h2kH5Uq5Es",
    "Dr. Strangelove": "B6P9k7R4hXY",
    "Shaun of the Dead": "LIfcaZ5pCjs",
    "Hot Fuzz": "ayTnvVpjDww",
    "What We Do in the Shadows": "IAZEWtyhpes",
    "The Shining": "S014oGZiSjc",
    "The Exorcist": "UW5pQpmQ6Hk",
    "A Quiet Place Part II": "XEMwSdne6UE",
    "The Conjuring": "ejMMTaDIuS4",
    "It": "FnCdOQsX5kc",
    "Split": "84TouqfIsyI",
    "It Follows": "HkZYzOH9YQM",
    "The Babadook": "k5WQZzDRzGc",
    "Donnie Darko": "ZZv1R3E7sD4",
    "Trainspotting": "8Lux-OI7lSw",
    "Inglourious Basterds": "KnrRy6kSFF0",
    "Django Unchained": "eUdM9vrCbow",
    "Kill Bill: Volume 1": "ot6C1ZKyiME",
    "Reservoir Dogs": "vayksn4Y93A",
    "Catch Me If You Can": "71rDQ7z4eFg",
    "Taxi Driver": "UUxD4-dEzn0",
    "Raging Bull": "6Fn7C7xYb7c",
    "Snowpiercer": "nX5PwfEMhm0",
    "The Host": "eAAX7Mdj_JM",
    "Braveheart": "wj0jfT1L6Wk",
    "Lawrence of Arabia": "6XQ26WmFdUg",
    "American Beauty": "3ycmmJ6rxA8",
    "Se7en": "znmZoVkC3_I",
    "Birdman": "uJfLoE6hanc",
    "The Revenant": "LoebZZ8K5N0",
    "Lost in Translation": "W6iMi0vVD5I",
    "Eternal Sunshine of the Spotless Mind": "rnb5eqgq3RU",
    "Requiem for a Dream": "0nU7dC9bIDg",
    "Magnolia": "KJ0gE7mM_fc",
    "The Banshees of Inisherin": "iRu1scI7x0w",
    "Past Lives": "kUwZ3e4nLq8",
    "Captain America: Civil War": "dKrVh0R7kFk",
    "Mission: Impossible - Fallout": "XiHiW4N7TZQ",
    "John Wick": "2AUmvWn2kMU",
    "John Wick: Chapter 4": "qSpCJfPwiaA",
    "The Lord of the Rings: The Two Towers": "LbfMDwcLazk",
    "The Lord of the Rings: The Return of the King": "r5X-hFfUnBc",
    "Pirates of the Caribbean: The Curse of the Black Pearl": "naQr0uTrH_s",
    "Indiana Jones and the Raiders of the Lost Ark": "0W0oN5I_bjw",
    "Die Hard": "jaJuwUowY4A",
    "Aliens": "XKSxYw0pMCc",
    "Predator": "JaRMi9b7U3A",
    "The Bourne Ultimatum": "3qWpsO34Cck",
    "Casino Royale": "36mnx8dBVrI",
    "Skyfall": "6kw1UVovByw",
    "Kingsman: The Secret Service": "kl8F-8tR8to",
    "Edge of Tomorrow": "vw61gCe2oqI",
    "Thor: Ragnarok": "ue80QMTX_EY",
    "Guardians of the Galaxy": "2LIQ2-PZBC8",
    "Black Panther": "xjDjIWPwcPU",
    "Wonder Woman": "1Q8fG0TtVAY",
    "Spider-Man: Homecoming": "39udgGPy1Mg",
    "Doctor Strange": "HSzx-zryEgM",
    "Logan": "Div0iPkS0Ig",
    "X-Men: Days of Future Past": "gsjtg7m1MMM",
    "Hacksaw Ridge": "s2-1hz1G1x8",
    "Baby Driver": "z2z857RSfhk",
    "Uncharted": "eHp3MbsCbMg",
    "Extraction": "L6P3nUmQVqE",
    "No Time to Die": "BIhNsAtPbPI",
    "Fast Five": "mY41j2R3t_Q",
    "Furious 7": "Skpu5HaVkOc",
    "Captain America: The Winter Soldier": "7SlILk2WMTI",
    "Shang-Chi and the Legend of the Ten Rings": "8YjFbMbfXaQ",
    "Eternals": "x_me3xsvDgk",
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

poster_fixed = 0
trailer_fixed = 0
errors = 0

for m in movies:
    title = m['title']
    
    # --- Fix 1: Poster URL via OMDB API ---
    try:
        url = f"https://www.omdbapi.com/?t={urllib.parse.quote(title)}&apikey=trilogy"
        req = urllib.request.Request(url, headers=headers)
        res = urllib.request.urlopen(req, timeout=5)
        data = json.loads(res.read().decode())
        
        if data.get('Response') == 'True':
            omdb_poster = data.get('Poster', '')
            if omdb_poster and omdb_poster != 'N/A' and omdb_poster != m['poster_url']:
                cursor.execute("UPDATE movies SET poster_url = ? WHERE id = ?", (omdb_poster, m['id']))
                poster_fixed += 1
                print(f"[POSTER] {title}: updated")
            elif omdb_poster and omdb_poster != 'N/A':
                print(f"[POSTER] {title}: already correct")
            else:
                print(f"[POSTER] {title}: no poster from OMDB")
        else:
            print(f"[POSTER] {title}: OMDB not found")
    except Exception as e:
        errors += 1
        print(f"[POSTER ERROR] {title}: {e}")
    
    # --- Fix 2: Trailer URL ---
    yt_id = YOUTUBE_TRAILERS.get(title)
    if yt_id:
        correct_trailer = f"https://www.youtube.com/embed/{yt_id}"
        if m['trailer_url'] != correct_trailer:
            cursor.execute("UPDATE movies SET trailer_url = ? WHERE id = ?", (correct_trailer, m['id']))
            trailer_fixed += 1
            print(f"[TRAILER] {title}: fixed -> {correct_trailer}")
    else:
        print(f"[TRAILER] {title}: no known trailer ID, keeping as-is")
    
    time.sleep(0.2)  # Rate limit

conn.commit()
conn.close()

print(f"\n=== SUMMARY ===")
print(f"Posters fixed: {poster_fixed}")
print(f"Trailers fixed: {trailer_fixed}")
print(f"Errors: {errors}")
print("Done!")
