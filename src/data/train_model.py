import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import lightgbm as lgb

df = pd.read_csv('data/features.csv')

# Features we'll use
features = [
    'director_score', 'cast_score', 'popularity', 'vote_average',
    'genre_action', 'genre_drama', 'genre_comedy', 
    'genre_romance', 'genre_thriller'
]

X = df[features]
y = df['log_opening_day']

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = lgb.LGBMRegressor(n_estimators=500, learning_rate=0.05)
model.fit(X_train, y_train)

# Evaluate
y_pred = model.predict(X_test)
mae = mean_absolute_error(np.expm1(y_test), np.expm1(y_pred))
r2 = r2_score(y_test, y_pred)

print(f"MAE: ₹{mae:.2f} Cr")
print(f"R2 Score: {r2:.3f}")

# Feature importance
import matplotlib.pyplot as plt
lgb.plot_importance(model, max_num_features=10)
plt.tight_layout()
plt.savefig('data/feature_importance.png')
print("Feature importance saved!")
