import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import pickle

df = pd.read_csv('data/clean_weather.csv')

X = df[['temp', 'humidity', 'wind']]
y = df['temp']

model = RandomForestRegressor()
model.fit(X, y)

pickle.dump(model, open('models/model.pkl', 'wb'))

print("✅ Model trained using real dataset")