import urllib.request, urllib.parse, json

# Test OMDB API on a few movies
test_titles = ["Interstellar", "Inception", "The Dark Knight", "Mad Max: Fury Road", "The Shawshank Redemption"]

for title in test_titles:
    url = f"https://www.omdbapi.com/?t={urllib.parse.quote(title)}&apikey=trilogy"
    try:
        res = urllib.request.urlopen(url, timeout=5)
        data = json.loads(res.read())
        poster = data.get('Poster', 'N/A')
        if poster and poster != 'N/A':
            print(f"[OK] {title}: poster found")
        else:
            print(f"[MISSING] {title}: No poster from OMDB")
    except Exception as e:
        print(f"[ERROR] {title}: {e}")
