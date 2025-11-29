from src.recommender import recommend_books

print("📚 Dystopian Movie → Book Recommender")
print("Type a movie title (dystopian, 2010s) or 'exit' to quit.")

while True:
    movie_title = input("You: ").strip()
    if movie_title.lower() == "exit":
        break
    results = recommend_books(movie_title)
    if results:
        print("🤖 Recommended books:")
        for book in results:
            print(f" • {book['title']} by {book['author']} (score: {book['score']:.3f})")
    else:
        print(f"🤖 Sorry, I don’t know the movie '{movie_title}'. Try another one.")
