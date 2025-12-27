import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

# Example training data with features and labels
data = {
    "failed_count": [1, 3, 5, 7, 10],
    "success_count": [10, 8, 5, 3, 0],
    "unique_usernames": [2, 4, 5, 6, 8],
    "time_span": [100, 300, 600, 900, 1200],  # in seconds
    "label": [0, 1, 2, 2, 2]  # 0=LOW, 1=MEDIUM, 2=HIGH risk
}
df = pd.DataFrame(data)

X = df[["failed_count", "success_count", "unique_usernames", "time_span"]]
y = df["label"]

# Train a Random Forest classifier
model = RandomForestClassifier(random_state=42)
model.fit(X, y)

# Save the trained model to a file
with open("risk_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model trained and saved as risk_model.pkl")
