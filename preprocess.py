import pandas as pd
import ast

df = pd.read_csv('data/wheather_data.csv')

# Remove empty rows
df = df.dropna(subset=['location', 'current'])

# Convert string → dictionary safely
def safe_eval(x):
    try:
        return ast.literal_eval(x)
    except:
        return {}

df['location'] = df['location'].apply(safe_eval)
df['current'] = df['current'].apply(safe_eval)

# Extract features safely
df['city'] = df['location'].apply(lambda x: x.get('name', 'Unknown'))
df['lat'] = df['location'].apply(lambda x: x.get('lat', 0))
df['lon'] = df['location'].apply(lambda x: x.get('lon', 0))

df['temp'] = df['current'].apply(lambda x: x.get('temp_c', 0))
df['humidity'] = df['current'].apply(lambda x: x.get('humidity', 0))
df['wind'] = df['current'].apply(lambda x: x.get('wind_kph', 0))

# Final clean dataset
df = df[['city', 'lat', 'lon', 'temp', 'humidity', 'wind']]

# Remove rows with zero values
df = df[(df['temp'] != 0) & (df['humidity'] != 0)]

# Save
df.to_csv('data/clean_weather.csv', index=False)

print("✅ Clean dataset created!")
print(df.head())