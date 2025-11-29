import os
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = os.path.dirname(os.path.abspath(__file__))  
ASSETS_DIR = os.path.join(BASE_DIR, "../assets")      

with open(os.path.join(ASSETS_DIR, "movies.json"), encoding="utf-8") as f:
    movies = json.load(f)

with open(os.path.join(ASSETS_DIR, "books.json"), encoding="utf-8") as f:
    books = json.load(f)

book_summaries = [book["summary"] for book in books]
vectorizer = TfidfVectorizer()
book_matrix = vectorizer.fit_transform(book_summaries)

def recommend_books(movie_title, n=3):
    movie = next((m for m in movies if m["title"].lower() == movie_title.lower()), None)
    if not movie:
        return None
    
    movie_vec = vectorizer.transform([movie["plot"]])
    similarities = cosine_similarity(movie_vec, book_matrix).flatten()
    
    top_indices = similarities.argsort()[-n:][::-1]
    return [
    {
        "title": books[i]["title"],
        "author": books[i]["author"],
        "score": float(similarities[i])
    }
    for i in top_indices
]

