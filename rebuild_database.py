"""
Rebuild Database Script
Deletes the old database and re-seeds from scratch with:
1. seed_data.py - 20 top blockbuster movies
2. seed_franchises.py - 9 additional franchise movies
3. seed_extended_300.py - 300 extended catalog movies
4. seed_top50_grossing.py - 29 top-50 highest grossing movies (new)
5. seed_additional_300.py - 331 additional diverse movies (new)

Total: ~689 unique movies
"""
import os
import sys

DB_PATH = os.path.join(os.path.dirname(__file__), 'movie_recommendation.db')

def rebuild():
    # Step 1: Delete old database
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        print(f"Deleted old database: {DB_PATH}")
    else:
        print("No existing database found. Creating fresh.")

    # Step 2: Seed base movies (20)
    print("\n--- Seeding base movies (seed_data.py) ---")
    from seed_data import seed_database as seed_base
    seed_base()

    # Step 3: Seed franchise movies (9)
    print("\n--- Seeding franchise movies (seed_franchises.py) ---")
    from seed_franchises import seed_database as seed_franchises
    seed_franchises()

    # Step 4: Seed extended catalog (300)
    print("\n--- Seeding extended catalog (seed_extended_300.py) ---")
    from seed_extended_300 import seed_database as seed_extended
    seed_extended()

    # Step 5: Seed top 50 highest grossing movies (29 new)
    print("\n--- Seeding top 50 highest grossing movies (seed_top50_grossing.py) ---")
    from seed_top50_grossing import seed_database as seed_top50
    seed_top50()

    # Step 6: Seed additional 300+ movies (331 new)
    print("\n--- Seeding additional diverse movies (seed_additional_300.py) ---")
    from seed_additional_300 import seed_database as seed_add300
    seed_add300()

    # Step 7: Seed franchise data (top 50 franchises, 115 new movies)
    print("\n--- Seeding franchise data (seed_franchises_full.py) ---")
    from seed_franchises_full import seed_database as seed_franchises_full
    seed_franchises_full()

    # Step 8: Verify
    print("\n--- Verification ---")
    from database import get_db_connection
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM movies")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM movies WHERE poster_url NOT LIKE 'https://images.unsplash.com%'")
    with_poster = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(DISTINCT title) FROM movies")
    unique_titles = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM movies WHERE trailer_url != '' AND trailer_url IS NOT NULL")
    with_trailer = cursor.fetchone()[0]
    conn.close()

    print(f"Total movies in database: {total}")
    print(f"Unique titles: {unique_titles}")
    print(f"Movies with custom posters: {with_poster}")
    print(f"Movies with trailers: {with_trailer}")
    print(f"\nDatabase rebuild complete! (695+ movies)")

if __name__ == '__main__':
    rebuild()
