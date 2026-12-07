import unittest
from unittest.mock import patch
import psycopg
import app as cinema

MOVIES = [{'title': 'Тест', 'year': 2020, 'genre': 'Драма'}]

class CinemaTests(unittest.TestCase):
    def setUp(self):
        self.client = cinema.app.test_client()

    @patch.object(cinema, 'catalog', return_value=MOVIES)
    def test_index_and_draw(self, _):
        self.assertIn('Кино-рулетка', self.client.get('/').get_data(as_text=True))
        self.assertIn('Тест', self.client.get('/draw?genre=Драма').get_data(as_text=True))
        self.assertIn('нет фильмов', self.client.get('/draw?genre=Несуществующий').get_data(as_text=True))

    @patch.object(cinema, 'catalog', return_value=MOVIES)
    def test_invalid_film(self, _):
        self.assertEqual(self.client.post('/movies', data={'title': '', 'year': '2020', 'genre': 'Драма'}).status_code, 400)

    @patch.object(cinema, 'catalog', side_effect=psycopg.OperationalError())
    def test_database_unavailable(self, _):
        self.assertEqual(self.client.get('/').status_code, 503)

if __name__ == '__main__':
    unittest.main()
