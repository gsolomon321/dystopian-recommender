from flask import Flask, request, jsonify
from recommender import recommend_books

app = Flask(__name__)

@app.route("/recommend", methods=["GET"])
def recommend():
    movie_title = request.args.get("title")
    n = request.args.get("n", 3)

    if movie_title is None:
        return jsonify({"error": "Missing 'title' parameter."}), 400
    
    try:
        n = int(n)
    except ValueError:
        return jsonify({"error": "'n' must be an integer."}), 400

    results = recommend_books(movie_title, n)
    if results is None:
        return jsonify({"error": f"Movie '{movie_title}' not found."}), 404

    return jsonify({"movie": movie_title, "recommendations": results})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
