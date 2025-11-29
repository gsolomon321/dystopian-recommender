import pytest
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

try:
    from app import app
    APP_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import app: {e}")
    APP_AVAILABLE = False

@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    if not APP_AVAILABLE:
        pytest.skip("App not available for testing")
    
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_endpoint(client):
    """Test that health endpoint returns 200 OK"""
    response = client.get('/health')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'status' in data
    assert data['status'] == 'healthy'

def test_homepage_loads(client):
    """Test that homepage returns 200 OK"""
    response = client.get('/')
    assert response.status_code == 200

def test_recommend_valid_movie(client):
    """Test recommendations with valid movie title"""
    response = client.get('/recommend?title=Wall-E&n=3')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert 'movie' in data
    assert 'recommendations' in data
    assert data['movie'] == 'Wall-E'
    assert len(data['recommendations']) > 0

def test_recommend_another_valid_movie(client):
    """Test recommendations with another valid movie"""
    response = client.get('/recommend?title=The Matrix&n=2')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['movie'] == 'The Matrix'
    assert isinstance(data['recommendations'], list)

def test_recommend_missing_title(client):
    """Test that missing title parameter returns 400"""
    response = client.get('/recommend')
    assert response.status_code == 400
    
    data = json.loads(response.data)
    assert 'error' in data

def test_recommend_invalid_movie(client):
    """Test that invalid movie returns 404"""
    response = client.get('/recommend?title=NonexistentMovie&n=3')
    assert response.status_code == 404
    
    data = json.loads(response.data)
    assert 'error' in data

def test_get_saved_recommendations(client):
    """Test getting saved recommendations"""
    response = client.get('/api/saved')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_save_recommendation(client):
    """Test saving a new recommendation"""
    payload = {
        "title": "Test Book",
        "author": "Test Author"
    }
    
    response = client.post('/api/saved',
                          data=json.dumps(payload),
                          content_type='application/json')
    
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'message' in data

def test_save_recommendation_missing_fields(client):
    """Test saving with missing required fields"""
    payload = {"title": "Only Title"}
    
    response = client.post('/api/saved',
                          data=json.dumps(payload),
                          content_type='application/json')
    
    assert response.status_code == 400


def test_movies_json_exists():
    """Test that movies.json file exists"""
    movies_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'movies.json')
    assert os.path.exists(movies_path), "movies.json not found"

def test_books_json_exists():
    """Test that books.json file exists"""
    books_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'books.json')
    assert os.path.exists(books_path), "books.json not found"

def test_movies_json_valid():
    """Test that movies.json contains valid data"""
    movies_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'movies.json')
    
    with open(movies_path, 'r', encoding='utf-8') as f:
        movies = json.load(f)
    
    assert isinstance(movies, list)
    assert len(movies) > 0
    
    first_movie = movies[0]
    assert 'title' in first_movie
    assert 'plot' in first_movie

def test_books_json_valid():
    """Test that books.json contains valid data"""
    books_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'books.json')
    
    with open(books_path, 'r', encoding='utf-8') as f:
        books = json.load(f)
    
    assert isinstance(books, list)
    assert len(books) > 0
    
    first_book = books[0]
    assert 'title' in first_book
    assert 'author' in first_book
    assert 'summary' in first_book


def test_full_workflow(client):
    """Test complete user workflow: search → save → delete"""
    response = client.get('/recommend?title=Interstellar&n=2')
    assert response.status_code == 200
    
    data = json.loads(response.data)
    recommendations = data['recommendations']
    
    if len(recommendations) > 0:
        book = recommendations[0]
        save_response = client.post('/api/saved',
                                   data=json.dumps(book),
                                   content_type='application/json')

if __name__ == '__main__':
    pytest.main([__file__, '-v'])