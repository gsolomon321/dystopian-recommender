from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import json
import sys

sys.path.insert(0, os.path.dirname(__file__))
from recommender import recommend_books as tfidf_recommend

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "model": "TF-IDF Cosine Similarity"
    }), 200

@app.route("/recommend", methods=["GET"])
def recommend():
    movie_title = request.args.get("title")
    n = int(request.args.get("n", 3))

    if not movie_title:
        return jsonify({"error": "Missing 'title' parameter"}), 400

    try:
        results = tfidf_recommend(movie_title, n)
        
        if results is None:
            return jsonify({
                "error": f"Movie '{movie_title}' not found in database.",
                "hint": "Try: Wall-E, The Matrix, Interstellar, Blade Runner, The Terminator",
                "available_movies": [
                    "Interstellar", "The Maze Runner", "The Terminator",
                    "The Matrix", "Planet of the Apes", "City of Ember",
                    "Oblivion", "The 5th Wave", "Blade Runner", "Wall-E"
                ]
            }), 404
        
        return jsonify({"movie": movie_title, "recommendations": results})
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

SAVED_FILE = "assets/user_recommendations.json"

def load_saved_data():
    if not os.path.exists(SAVED_FILE):
        return []
    try:
        with open(SAVED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []

def save_data(data):
    os.makedirs(os.path.dirname(SAVED_FILE), exist_ok=True)
    with open(SAVED_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

@app.route("/api/saved", methods=["GET"])
def get_saved():
    return jsonify(load_saved_data())

@app.route("/api/saved", methods=["POST"])
def add_saved():
    item = request.json
    if not item or 'title' not in item or 'author' not in item:
        return jsonify({"error": "Missing title or author"}), 400
    data = load_saved_data()
    data.append(item)
    save_data(data)
    return jsonify({"message": "Saved"}), 201

@app.route("/api/saved/<int:index>", methods=["PUT"])
def update_saved(index):
    item = request.json
    data = load_saved_data()
    if 0 <= index < len(data):
        data[index] = item
        save_data(data)
        return jsonify({"message": "Updated"})
    return jsonify({"error": "Index out of range"}), 404

@app.route("/api/saved/<int:index>", methods=["DELETE"])
def delete_saved(index):
    data = load_saved_data()
    if 0 <= index < len(data):
        data.pop(index)
        save_data(data)
        return jsonify({"message": "Deleted"})
    return jsonify({"error": "Index out of range"}), 404


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    print(f"🚀 Starting Dystopian Recommender on port {port}")
    print(f"   Model: TF-IDF Cosine Similarity")
    print(f"   Available movies: 10 dystopian films")
    app.run(host="0.0.0.0", port=port, debug=False)