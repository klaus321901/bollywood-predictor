import requests
import pandas as pd
import time
from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
BASE_URL = 'https://api.themoviedb.org/3'

def search_movie(title):
    url = f"{BASE_URL}/search/movie"
    params = {
        'api_key': API_KEY,
        'query': title,
        'language': 'en-US'
    }
    r = requests.get(url, params=params)
    results = r.json().get('results', [])
    return results[0] if results else None

def get_movie_details(tmdb_id):
    url = f"{BASE_URL}/movie/{tmdb_id}"
    params = {
        'api_key': API_KEY,
        'append_to_response': 'credits'
    }
    r = requests.get(url, params=params)
    return r.json()

# Test with one movie first
movie = search_movie("Dangal")
print("Found:", movie['title'], "| ID:", movie['id'])

details = get_movie_details(movie['id'])
print("Genre:", details['genres'])
print("Director:", [c['name'] for c in details['credits']['crew'] if c['job'] == 'Director'])
print("Cast:", [c['name'] for c in details['credits']['cast'][:3]])
print("Poster:", details['poster_path'])
# Load our dataset
df = pd.read_csv('data/raw/movie_data.csv')

results = []

for i, row in df.iterrows():
    try:
        movie = search_movie(row['Movie Name'])
        if not movie:
            continue
            
        details = get_movie_details(movie['id'])
        
        results.append({
            'movie_name': row['Movie Name'],
            'opening_day': row['Opening Day'],
            'tmdb_id': movie['id'],
            'genre': ', '.join([g['name'] for g in details['genres']]),
            'director': next((c['name'] for c in details['credits']['crew'] if c['job'] == 'Director'), None),
            'cast': ', '.join([c['name'] for c in details['credits']['cast'][:3]]),
            'poster': details['poster_path'],
            'overview': details['overview'],
            'popularity': details['popularity'],
            'vote_average': details['vote_average'],
            'release_date': details.get('release_date', None), 
        })
        
        print(f"✅ {i}/{len(df)} - {row['Movie Name']}")
        time.sleep(0.3)  # be polite to API
        
    except Exception as e:
        print(f"❌ {row['Movie Name']} - {e}")
        continue

# Save
enriched_df = pd.DataFrame(results)
enriched_df.to_csv('data/enriched_movies.csv', index=False)
print(f"\nDone! Saved {len(enriched_df)} movies.")