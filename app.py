import streamlit as st
import pickle
import pandas as pd
import requests
import os
import urllib.parse

# ---------------- PATH SETUP ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

movies_dict = pickle.load(open(os.path.join(BASE_DIR, 'movies.pkl'), 'rb'))
similarity = pickle.load(open(os.path.join(BASE_DIR, 'similarity.pkl'), 'rb'))

movies = pd.DataFrame(movies_dict)

# ---------------- TMDB POSTER FUNCTION (V3 API) ----------------
def fetch_poster(movie_title):
    try:
        api_key = "520f57aecc71309831fa3c70dd26112c"   
        encoded_title = urllib.parse.quote(movie_title)

        search_url = (
            f"https://api.themoviedb.org/3/search/movie"
            f"?api_key={api_key}&query={encoded_title}"
        )

        response = requests.get(search_url, timeout=5)
        data = response.json()

        if not data.get("results"):
            return None

        # pick the first result that actually has a poster
        for movie in data["results"]:
            poster_path = movie.get("poster_path")
            if poster_path:
                return "https://image.tmdb.org/t/p/w500" + poster_path

        return None

    except Exception as e:
        print("Poster fetch error:", e)
        return None


# ---------------- RECOMMEND FUNCTION (4 POSTERS GUARANTEED) ----------------
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movies = []
    recommended_movies_posters = []

    for i in movies_list:
        title = movies.iloc[i[0]].title

        if title == movie:
            continue

        poster = fetch_poster(title)

        # ONLY accept movies that have posters
        if poster:
            recommended_movies.append(title)
            recommended_movies_posters.append(poster)

        # stop once we have 4
        if len(recommended_movies) == 4:
            break

    return recommended_movies, recommended_movies_posters


# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="Movie Recommender", layout="wide")

st.title("🎬 Movie Recommender System")
st.write("Select a movie to get recommendations")

selected_movie_name = st.selectbox(
    "Movie Name",
    movies['title'].values
)

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    cols = st.columns(4)

    for i in range(4):
        with cols[i]:
            st.subheader(names[i])
            st.image(posters[i])
