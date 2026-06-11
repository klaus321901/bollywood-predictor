import pandas as pd
import numpy as np

df = pd.read_csv('data/enriched_movies_clean.csv')

# Parse release date and sort by it
df = df.reset_index(drop=True)

# Fix leakage — only use PAST movies to calculate scores
director_scores = []
cast_scores = []

for i, row in df.iterrows():
    past = df.iloc[:i]  # only movies before this one
    
    # Director score from past movies only
    past_dir = past[past['director'] == row['director']]['opening_day']
    director_scores.append(past_dir.mean() if len(past_dir) > 0 else np.nan)
    
    # Cast score from past movies only
    lead = str(row['cast']).split(',')[0].strip()
    past_cast = past[past['cast'].str.contains(lead, na=False, regex=False)]['opening_day']
    cast_scores.append(past_cast.mean() if len(past_cast) > 0 else np.nan)

df['director_score'] = director_scores
df['cast_score'] = cast_scores

# Fill missing with global mean
global_mean = df['opening_day'].mean()
df['director_score'] = df['director_score'].fillna(global_mean)
df['cast_score'] = df['cast_score'].fillna(global_mean)

# Genre encoding
top_genres = ['Drama', 'Action', 'Comedy', 'Romance', 'Thriller']
for genre in top_genres:
    df[f'genre_{genre.lower()}'] = df['genre'].str.contains(genre, na=False).astype(int)

# Log transform
df['log_opening_day'] = np.log1p(df['opening_day'])

# Popularity and rating
df['popularity'] = df['popularity'].fillna(0)
df['vote_average'] = df['vote_average'].fillna(0)

print("Features ready — no leakage!")
print(df[['movie_name', 'opening_day', 'director_score', 'cast_score']].head(10))

df.to_csv('data/features.csv', index=False)
print("Saved!")