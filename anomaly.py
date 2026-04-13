from sklearn.ensemble import IsolationForest
import numpy as np

model = IsolationForest(contamination=0.1)

historical = np.array([[5],[7],[10],[12],[8],[9],[6],[11],[13],[7]])
model.fit(historical)

def detect_anomaly(wind_speed):
    pred = model.predict([[wind_speed]])
    return 1 if pred[0] == -1 else 0
