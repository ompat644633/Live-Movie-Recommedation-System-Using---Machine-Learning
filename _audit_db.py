import sqlite3
conn = sqlite3.connect(r'D:\OM\Movie Recommendation\Anti gravity movie recommendation 28-07-2026\movie_recommendation.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check some poster URLs
c.execute("SELECT title, poster_url FROM movies LIMIT 30")
print("=== SAMPLE POSTER URLs ===")
for r in c.fetchall():
    print(f"{r['title']}: {r['poster_url'][:80]}...")

# Check some trailer URLs
c.execute("SELECT title, trailer_url FROM movies LIMIT 30")
print("\n=== SAMPLE TRAILER URLs ===")
for r in c.fetchall():
    print(f"{r['title']}: {r['trailer_url']}")

# Count movies with broken/potentially wrong poster paths
c.execute("SELECT COUNT(*) FROM movies WHERE poster_url NOT LIKE '%image.tmdb.org%'")
print(f"\nNon-TMDB posters: {c.fetchone()[0]}")

# Check for empty/invalid trailers
c.execute("SELECT COUNT(*) FROM movies WHERE trailer_url IS NULL OR trailer_url = '' OR trailer_url = 'None'")
print(f"Empty trailers: {c.fetchone()[0]}")

c.execute("SELECT COUNT(*) FROM movies WHERE trailer_url NOT LIKE '%youtube%' AND trailer_url NOT LIKE '%youtu%'")
print(f"Non-YouTube trailers: {c.fetchone()[0]}")

conn.close()
