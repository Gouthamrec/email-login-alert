# # ml_realtime_monitor.py

# import mysql.connector
# import pickle
# import time
# from datetime import datetime
# from sklearn.ensemble import RandomForestClassifier
# import numpy as np
# import pandas as pd

# MODEL_PATH = "risk_model.pkl"

# def fetch_recent_login_data(minutes=5):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     query = f"""
#     SELECT username, status, login_time
#     FROM login_logs
#     WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
#     """

#     cursor.execute(query)
#     rows = cursor.fetchall()

#     cursor.close()
#     conn.close()
#     return rows

# def extract_features(rows):
#     if not rows:
#         return None

#     failed_count = sum(1 for r in rows if r['status'] == 'failed')
#     success_count = sum(1 for r in rows if r['status'] == 'success')
#     unique_usernames = len(set(r['username'] for r in rows))

#     times = [r['login_time'] for r in rows]
#     time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

#     return [failed_count, success_count, unique_usernames, time_span]

# def load_model(path):
#     with open(path, "rb") as f:
#         model = pickle.load(f)
#     return model

# def save_risk_event(risk_level, features):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor()

#     insert_query = """
#     INSERT INTO risk_events (risk_level, failed_count, success_count, unique_usernames, time_span, event_time)
#     VALUES (%s, %s, %s, %s, %s, %s)
#     """

#     # Convert numpy types to native Python types before insertion
#     risk_level_int = int(risk_level)
#     failed_count = int(features[0])
#     success_count = int(features[1])
#     unique_usernames = int(features[2])
#     time_span = float(features[3])

#     cursor.execute(insert_query, (
#         risk_level_int,
#         failed_count,
#         success_count,
#         unique_usernames,
#         time_span,
#         datetime.now()
#     ))
#     conn.commit()
#     cursor.close()
#     conn.close()

# def monitor(interval=60):
#     model = load_model(MODEL_PATH)
#     print("Starting real-time risk monitoring... Press Ctrl+C to stop.")

#     try:
#         while True:
#             rows = fetch_recent_login_data(minutes=5)
#             features = extract_features(rows)

#             if features is None:
#                 print(f"[{datetime.now()}] No recent login data found to analyze.")
#             else:
#                 print(f"[{datetime.now()}] Features extracted: Failed={features[0]}, Success={features[1]}, Unique Users={features[2]}, Time Span={features[3]:.2f}s")

#                 # Prepare features as dataframe to avoid sklearn warning
#                 features_df = pd.DataFrame([features], columns=['failed_count', 'success_count', 'unique_usernames', 'time_span'])

#                 risk_level = model.predict(features_df)[0]

#                 print(f"[{datetime.now()}] Risk Level Predicted: {risk_level}")

#                 save_risk_event(risk_level, features)

#             time.sleep(interval)
#     except KeyboardInterrupt:
#         print("\nMonitoring stopped by user.")

# if __name__ == "__main__":
#     monitor()

# ml_realtime_monitor.py

# import mysql.connector
# import pickle
# import time
# from datetime import datetime
# from sklearn.ensemble import RandomForestClassifier
# import numpy as np
# import pandas as pd

# MODEL_PATH = "risk_model.pkl"

# def fetch_recent_login_data(minutes=5):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     query = f"""
#     SELECT username, status, login_time, ip_address
#     FROM login_logs
#     WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
#     """

#     cursor.execute(query)
#     rows = cursor.fetchall()

#     cursor.close()
#     conn.close()
#     return rows

# def extract_features(rows):
#     if not rows:
#         return None

#     failed_count = sum(1 for r in rows if r['status'] == 'failed')
#     success_count = sum(1 for r in rows if r['status'] == 'success')
#     unique_usernames = len(set(r['username'] for r in rows))

#     times = [r['login_time'] for r in rows]
#     time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

#     return [failed_count, success_count, unique_usernames, time_span]

# def load_model(path):
#     with open(path, "rb") as f:
#         model = pickle.load(f)
#     return model

# def save_risk_event(username, risk_level, features, reason=None, ip_address=None):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor()

#     insert_query = """
#     INSERT INTO risk_events 
#     (username, risk_level, failed_count, success_count, unique_usernames, time_span, reason, ip_address, event_time)
#     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
#     """

#     risk_level_int = int(risk_level)
#     failed_count = int(features[0])
#     success_count = int(features[1])
#     unique_usernames = int(features[2])
#     time_span = float(features[3]) if len(features) > 3 else 0.0
#     reason_str = reason if reason else "Aggregated risk model"

#     cursor.execute(insert_query, (
#         username,
#         risk_level_int,
#         failed_count,
#         success_count,
#         unique_usernames,
#         time_span,
#         reason_str,
#         ip_address,
#         datetime.now()
#     ))
#     conn.commit()
#     cursor.close()
#     conn.close()

# def check_behavioral_risk(username, login_time, ip_address):
#     """
#     Check if the login deviates from the user's usual behavior.
#     Returns risk level: 0=LOW,1=MEDIUM,2=HIGH, and reason string.
#     """

#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     cursor.execute("""
#         SELECT avg_login_hour, stddev_login_hour, known_ips
#         FROM user_behavior_profiles
#         WHERE username = %s
#     """, (username,))

#     profile = cursor.fetchone()
#     cursor.close()
#     conn.close()

#     if not profile:
#         return 0, "No behavior profile found"

#     avg_hour = profile['avg_login_hour']
#     stddev_hour = profile['stddev_login_hour']
#     known_ips = profile['known_ips'].split(',') if profile['known_ips'] else []

#     login_hour = login_time.hour + login_time.minute / 60

#     # Handle wrap-around (midnight)
#     hour_diff = abs(login_hour - avg_hour)
#     if hour_diff > 12:
#         hour_diff = 24 - hour_diff

#     time_anomaly = stddev_hour > 0 and (hour_diff > (2 * stddev_hour))
#     ip_anomaly = ip_address not in known_ips

#     if time_anomaly and ip_anomaly:
#         return 2, "Unusual login time and new IP address detected"
#     elif time_anomaly or ip_anomaly:
#         return 1, "Unusual login time or new IP address detected"
#     else:
#         return 0, "Login behavior normal"

# def monitor(interval=60):
#     model = load_model(MODEL_PATH)
#     print("Starting real-time risk monitoring... Press Ctrl+C to stop.")

#     try:
#         while True:
#             rows = fetch_recent_login_data(minutes=5)
#             features = extract_features(rows)

#             if features is None:
#                 print(f"[{datetime.now()}] No recent login data found to analyze.")
#             else:
#                 print(f"[{datetime.now()}] Features extracted: Failed={features[0]}, Success={features[1]}, Unique Users={features[2]}, Time Span={features[3]:.2f}s")

#                 # Prepare features as dataframe to avoid sklearn warning
#                 features_df = pd.DataFrame([features], columns=['failed_count', 'success_count', 'unique_usernames', 'time_span'])

#                 risk_level = model.predict(features_df)[0]

#                 print(f"[{datetime.now()}] Aggregated Risk Level Predicted: {risk_level}")

#                 # Save aggregated risk event with username as 'ALL' since aggregate is multi-user
#                 save_risk_event("ALL", risk_level, features)

#                 # Now check behavioral risk per login record in last 5 minutes
#                 for login in rows:
#                     if login['status'] != 'success':
#                         continue  # Only check successful logins for behavior

#                     username = login['username']
#                     login_time = login['login_time']
#                     ip_address = login.get('ip_address', '')

#                     behav_risk_level, reason = check_behavioral_risk(username, login_time, ip_address)

#                     print(f"[{datetime.now()}] Behavioral risk for user '{username}': Level={behav_risk_level}, Reason={reason}")

#                     if behav_risk_level > 0:
#                         # For behavior, features passed are minimal; you can customize as needed
#                         behav_features = [0, 1, 1, 0.0]  # failed_count, success_count, unique_usernames, time_span placeholders
#                         save_risk_event(username, behav_risk_level, behav_features, reason, ip_address)

#             time.sleep(interval)
#     except KeyboardInterrupt:
#         print("\nMonitoring stopped by user.")

# if __name__ == "__main__":
#     monitor()

# import mysql.connector
# import pickle
# import time
# from datetime import datetime
# import pandas as pd

# MODEL_PATH = "risk_model.pkl"

# # Mapping of risk levels to readable reasons
# RISK_REASONS = {
#     0: "Low risk: Normal login behavior",
#     1: "Medium risk: Multiple failed attempts detected",
#     2: "High risk: Possible brute force attack or suspicious activity"
# }

# def fetch_recent_login_data(minutes=5):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     query = f"""
#     SELECT username, status, login_time
#     FROM login_logs
#     WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
#     """

#     cursor.execute(query)
#     rows = cursor.fetchall()

#     cursor.close()
#     conn.close()
#     return rows

# def extract_features(rows):
#     if not rows:
#         return None

#     failed_count = sum(1 for r in rows if r['status'] == 'failed')
#     success_count = sum(1 for r in rows if r['status'] == 'success')
#     unique_usernames = len(set(r['username'] for r in rows))

#     times = [r['login_time'] for r in rows]
#     time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

#     return [failed_count, success_count, unique_usernames, time_span]

# def load_model(path):
#     with open(path, "rb") as f:
#         model = pickle.load(f)
#     return model

# def save_risk_event(risk_level, risk_reason, features):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor()

#     insert_query = """
#     INSERT INTO risk_events (risk_level, risk_reason, failed_count, success_count, unique_usernames, time_span, event_time)
#     VALUES (%s, %s, %s, %s, %s, %s, %s)
#     """

#     risk_level_int = int(risk_level)
#     failed_count = int(features[0])
#     success_count = int(features[1])
#     unique_usernames = int(features[2])
#     time_span = float(features[3])

#     cursor.execute(insert_query, (
#         risk_level_int,
#         risk_reason,
#         failed_count,
#         success_count,
#         unique_usernames,
#         time_span,
#         datetime.now()
#     ))
#     conn.commit()
#     cursor.close()
#     conn.close()

# def monitor(interval=60):
#     model = load_model(MODEL_PATH)
#     print("Starting real-time risk monitoring... Press Ctrl+C to stop.")

#     try:
#         while True:
#             rows = fetch_recent_login_data(minutes=5)
#             features = extract_features(rows)

#             if features is None:
#                 print(f"[{datetime.now()}] No recent login data found to analyze.")
#             else:
#                 print(f"[{datetime.now()}] Features extracted: Failed={features[0]}, Success={features[1]}, Unique Users={features[2]}, Time Span={features[3]:.2f}s")

#                 features_df = pd.DataFrame([features], columns=['failed_count', 'success_count', 'unique_usernames', 'time_span'])
#                 risk_level = model.predict(features_df)[0]
#                 risk_reason = RISK_REASONS.get(risk_level, "Unknown risk level")

#                 print(f"[{datetime.now()}] Risk Level Predicted: {risk_level} - {risk_reason}")

#                 save_risk_event(risk_level, risk_reason, features)

#             time.sleep(interval)
#     except KeyboardInterrupt:
#         print("\nMonitoring stopped by user.")

# if __name__ == "__main__":
#     monitor()

# import mysql.connector
# import pickle
# import time
# from datetime import datetime
# import pandas as pd

# MODEL_PATH = "risk_model.pkl"
# BEHAVIOR_MODEL_PATH = "user_behavior.pkl"


# # ---------------- DATABASE FETCH ----------------
# def fetch_recent_login_data(minutes=5):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     query = f"""
#     SELECT username, status, login_time, ip_address
#     FROM login_logs
#     WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
#     """

#     cursor.execute(query)
#     rows = cursor.fetchall()
#     cursor.close()
#     conn.close()
#     return rows


# # ---------------- FEATURE EXTRACTION ----------------
# def extract_features(rows):
#     if not rows:
#         return None

#     failed_count = sum(1 for r in rows if r['status'] == 'failed')
#     success_count = sum(1 for r in rows if r['status'] == 'success')
#     unique_users = len(set(r['username'] for r in rows))

#     times = [r['login_time'] for r in rows]
#     time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

#     return [failed_count, success_count, unique_users, time_span]


# # ---------------- MODEL LOADER ----------------
# def load_model(path):
#     with open(path, "rb") as f:
#         return pickle.load(f)


# # ---------------- BEHAVIOR ANOMALY DETECTION ----------------
# def detect_behavior_anomalies(login_row, behavior_profiles):
#     reasons = []

#     user = login_row['username']
#     ip = login_row['ip_address']
#     login_hour = login_row['login_time'].hour

#     # 🔴 No behavior profile
#     if user not in behavior_profiles:
#         reasons.append("No behavior profile for user (new or unseen user)")
#         return reasons

#     profile = behavior_profiles[user]

#     known_ips = profile.get("ip_addresses", [])
#     avg_hour = profile.get("avg_login_hour", None)

#     # 🔴 Unusual IP
#     if known_ips and ip not in known_ips:
#         reasons.append("Login from unknown IP address")

#     # 🔴 Unusual login time
#     if avg_hour is not None and abs(login_hour - avg_hour) > 3:
#         reasons.append("Login at unusual time compared to normal behavior")

#     return reasons


# # ---------------- SAVE RISK EVENT ----------------
# def save_risk_event(risk_level, features, reasons):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor()

#     query = """
#     INSERT INTO risk_events
#     (risk_level, failed_count, success_count, unique_usernames, time_span, reason, event_time)
#     VALUES (%s,%s,%s,%s,%s,%s,%s)
#     """

#     cursor.execute(query, (
#         int(risk_level),
#         int(features[0]),
#         int(features[1]),
#         int(features[2]),
#         float(features[3]),
#         "; ".join(reasons) if reasons else "No specific anomaly detected",
#         datetime.now()
#     ))

#     conn.commit()
#     cursor.close()
#     conn.close()


# # ---------------- REAL-TIME MONITOR ----------------
# def monitor(interval=60):
#     risk_model = load_model(MODEL_PATH)
#     behavior_model = load_model(BEHAVIOR_MODEL_PATH)

#     print("Starting real-time risk monitoring with behavior analysis...")

#     try:
#         while True:
#             rows = fetch_recent_login_data(5)
#             features = extract_features(rows)

#             if not features:
#                 print(f"[{datetime.now()}] No login activity.")
#                 time.sleep(interval)
#                 continue

#             df = pd.DataFrame([features],
#                               columns=["failed_count", "success_count",
#                                        "unique_usernames", "time_span"])

#             risk_level = risk_model.predict(df)[0]

#             all_reasons = set()

#             # --- SYSTEM LEVEL REASONS ---
#             if features[0] >= 10:
#                 all_reasons.add("High number of failed login attempts")

#             if features[2] >= 5:
#                 all_reasons.add("Multiple usernames targeted in short time")

#             if features[3] < 10 and features[0] > 5:
#                 all_reasons.add("Rapid login failures detected (possible brute force)")

#             # --- USER BEHAVIOR REASONS ---
#             for row in rows:
#                 for r in detect_behavior_anomalies(row, behavior_model):
#                     all_reasons.add(r)

#             print(f"\n[{datetime.now()}]")
#             print(f"Risk Level: {risk_level}")
#             print("Reasons:")
#             for r in all_reasons:
#                 print(" -", r)

#             save_risk_event(risk_level, features, list(all_reasons))
#             time.sleep(interval)

#     except KeyboardInterrupt:
#         print("\nMonitoring stopped.")


# if __name__ == "__main__":
#     monitor()

import mysql.connector
import pickle
import time
from datetime import datetime
import pandas as pd
import smtplib
from email.message import EmailMessage

# ---------------- PATHS ----------------
MODEL_PATH = "risk_model.pkl"
BEHAVIOR_MODEL_PATH = "user_behavior.pkl"

# ---------------- EMAIL CONFIG ----------------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = "gouthamrajendran06@gmail.com"       # 🔴 change
SENDER_PASSWORD = "Goutham@#2006"      # 🔴 Gmail App Password
RECEIVER_EMAIL = "murugadasharish2006@gmail.com" # 🔴 change

# ---------------- DATABASE FETCH ----------------
def fetch_recent_login_data(minutes=5):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    query = f"""
    SELECT username, status, login_time, ip_address
    FROM login_logs
    WHERE login_time > (NOW() - INTERVAL {minutes} MINUTE)
    """

    cursor.execute(query)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

# ---------------- FEATURE EXTRACTION ----------------
def extract_features(rows):
    if not rows:
        return None

    failed_count = sum(1 for r in rows if r['status'] == 'failed')
    success_count = sum(1 for r in rows if r['status'] == 'success')
    unique_users = len(set(r['username'] for r in rows))

    times = [r['login_time'] for r in rows]
    time_span = (max(times) - min(times)).total_seconds() if len(times) > 1 else 0

    return [failed_count, success_count, unique_users, time_span]

# ---------------- MODEL LOADER ----------------
def load_model(path):
    with open(path, "rb") as f:
        return pickle.load(f)

# ---------------- BEHAVIOR ANALYSIS ----------------
def detect_behavior_anomalies(login_row, behavior_profiles):
    reasons = []

    user = login_row['username']
    ip = login_row['ip_address']
    login_hour = login_row['login_time'].hour

    if user not in behavior_profiles:
        reasons.append("No behavior profile for user (new/unseen user)")
        return reasons

    profile = behavior_profiles[user]

    known_ips = profile.get("ip_addresses", [])
    avg_hour = profile.get("avg_login_hour")

    if known_ips and ip not in known_ips:
        reasons.append("Login from unknown IP address")

    if avg_hour is not None and abs(login_hour - avg_hour) > 3:
        reasons.append("Login at unusual time compared to normal behavior")

    return reasons

# ---------------- SAVE RISK EVENT ----------------
def save_risk_event(risk_level, features, reasons):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor()

    query = """
    INSERT INTO risk_events
    (risk_level, failed_count, success_count, unique_usernames,
     time_span, reason, event_time)
    VALUES (%s,%s,%s,%s,%s,%s,%s)
    """

    cursor.execute(query, (
        int(risk_level),
        int(features[0]),
        int(features[1]),
        int(features[2]),
        float(features[3]),
        "; ".join(reasons),
        datetime.now()
    ))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- EMAIL ALERT ----------------
def send_risk_email(risk_level, reasons, features):
    msg = EmailMessage()
    msg["Subject"] = f"🚨 SECURITY ALERT – RISK LEVEL {risk_level}"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL

    body = f"""
🚨 SECURITY RISK DETECTED 🚨

Risk Level : {risk_level}

Failed Attempts : {features[0]}
Successful Logins : {features[1]}
Unique Users : {features[2]}
Time Span : {features[3]} seconds

Reasons:
""" + "\n".join(f"- {r}" for r in reasons)

    msg.set_content(body)

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        print("📧 Email alert sent")
    except Exception as e:
        print("❌ Email failed:", e)

# ---------------- REAL-TIME MONITOR ----------------
def monitor(interval=60):
    risk_model = load_model(MODEL_PATH)
    behavior_model = load_model(BEHAVIOR_MODEL_PATH)

    print("🔥 Real-time monitoring started (Ctrl+C to stop)")

    try:
        while True:
            rows = fetch_recent_login_data(5)
            features = extract_features(rows)

            if not features:
                print(f"[{datetime.now()}] No activity")
                time.sleep(interval)
                continue

            df = pd.DataFrame([features],
                columns=["failed_count", "success_count",
                         "unique_usernames", "time_span"])

            risk_level = int(risk_model.predict(df)[0])

            reasons = set()

            # SYSTEM LEVEL
            if features[0] >= 10:
                reasons.add("High number of failed login attempts")

            if features[2] >= 5:
                reasons.add("Multiple usernames attacked")

            if features[3] < 10 and features[0] > 5:
                reasons.add("Rapid login failures (brute-force pattern)")

            # USER BEHAVIOR
            for row in rows:
                for r in detect_behavior_anomalies(row, behavior_model):
                    reasons.add(r)

            reasons = list(reasons)

            print(f"\n[{datetime.now()}]")
            print("Risk Level:", risk_level)
            for r in reasons:
                print(" -", r)

            save_risk_event(risk_level, features, reasons)

            # 🚨 EMAIL ONLY FOR HIGH RISK
            if risk_level == 2:
                send_risk_email(risk_level, reasons, features)

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitoring stopped")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    monitor()
