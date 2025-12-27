import mysql.connector
import pickle
from datetime import datetime, timedelta

# Path to your saved model
MODEL_PATH = "risk_model.pkl"

def fetch_recent_login_data(minutes=5):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    query = f"""
    SELECT username, status, login_time
    FROM login_logs
    WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows

def extract_features(rows):
    if not rows:
        return None

    failed_count = sum(1 for r in rows if r['status'] == 'failed')
    success_count = sum(1 for r in rows if r['status'] == 'success')
    unique_usernames = len(set(r['username'] for r in rows))

    times = [r['login_time'] for r in rows]
    time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

    return [failed_count, success_count, unique_usernames, time_span]

def load_model(path):
    with open(path, "rb") as f:
        model = pickle.load(f)
    return model

def predict_risk(features, model):
    # Model expects a 2D array [[features]]
    prediction = model.predict([features])
    return prediction[0]

def risk_level_str(label_num):
    mapping = {0: "LOW", 1: "MEDIUM", 2: "HIGH"}
    return mapping.get(label_num, "UNKNOWN")

if __name__ == "__main__":
    data = fetch_recent_login_data(minutes=5)
    features = extract_features(data)

    if features is None:
        print("No recent login data found to analyze.")
    else:
        print(f"Features extracted:\n"
              f"Failed Count: {features[0]}\n"
              f"Success Count: {features[1]}\n"
              f"Unique Usernames: {features[2]}\n"
              f"Time Span (seconds): {features[3]}")

        model = load_model(MODEL_PATH)
        print(f"Loaded model type: {type(model)}")

        risk_num = predict_risk(features, model)
        print(f"Predicted risk level: {risk_level_str(risk_num)}")
