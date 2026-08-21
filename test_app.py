import unittest
import json
from app import app
from database import init_db, get_db_connection
from seed_data import seed_database
from ml_recommender import content_based_recommendations, hybrid_recommendations
from live_scraper import get_or_fetch_movie, fetch_live_omdb_data

class MovieRecommendationTestCase(unittest.TestCase):

    def setUp(self):
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test_secret_key'
        self.client = app.test_client()
        seed_database()

    def test_database_connection_and_seed(self):
        """Verify database connects and contains seeded movies"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM movies")
        count = cursor.fetchone()['count']
        conn.close()
        self.assertGreater(count, 0, "Database should contain seeded movies")

    def test_content_based_recommendations(self):
        """Verify Content-Based Filtering returns relevant movies for Interstellar"""
        recs = content_based_recommendations(movie_id=1, top_n=5)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)
        titles = [r['title'] for r in recs]
        print(f"Content-Based Recommendations for Interstellar: {titles}")
        self.assertTrue(any(t in titles for t in ['The Martian', 'Gravity', 'Arrival', 'Dune: Part Two', 'Oppenheimer', 'Inception', 'The Dark Knight']))

    def test_hybrid_recommendations(self):
        """Verify Hybrid Recommendation Engine generates scored results"""
        recs = hybrid_recommendations(movie_id=1, user_id=None, top_n=5)
        self.assertIsInstance(recs, list)
        self.assertGreater(len(recs), 0)
        self.assertIn('hybrid_score', recs[0])

    def test_no_zero_rating_guarantee(self):
        """Verify live scraper or cached fallback guarantees non-zero IMDb and RT ratings"""
        movie = get_or_fetch_movie("Interstellar")
        self.assertIsNotNone(movie)
        self.assertGreater(movie['imdb_rating'], 0.0, "IMDb rating must never be 0")
        self.assertGreater(movie['rt_tomatometer'], 0, "Rotten Tomatoes score must never be 0")
        self.assertIsNotNone(movie['box_office_worldwide'], "Box office collection must be present")

    def test_home_route(self):
        """Test home page route HTTP status 200"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Movie', response.data)

    def test_movie_detail_route(self):
        """Test movie detail page displays ratings and box office data"""
        response = self.client.get('/movie/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'IMDb RATING', response.data)
        self.assertIn(b'TOMATOMETER', response.data)
        self.assertIn(b'Box Office Collection', response.data)

    def test_api_search(self):
        """Test API live search endpoint"""
        response = self.client.get('/api/search?q=Interstellar')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('results', data)
        self.assertGreater(len(data['results']), 0)
        self.assertEqual(data['results'][0]['title'], 'Interstellar')

    def test_api_recommendations(self):
        """Test REST API recommendations endpoint"""
        response = self.client.get('/api/recommendations?movie_id=1')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('recommendations', data)

if __name__ == '__main__':
    unittest.main()
