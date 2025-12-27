# import mysql.connector
# from datetime import datetime, timedelta
# import numpy as np

# def get_successful_logins(days=30):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor(dictionary=True)

#     query = f"""
#     SELECT username, ip_address, login_time
#     FROM login_logs
#     WHERE status = 'success'
#       AND login_time >= NOW() - INTERVAL {days} DAY
#     """

#     cursor.execute(query)
#     rows = cursor.fetchall()
#     cursor.close()
#     conn.close()
#     return rows

# def build_profiles(logins):
#     profiles = {}
#     for row in logins:
#         username = row['username']
#         login_time = row['login_time']
#         ip = row['ip_address']

#         if username not in profiles:
#             profiles[username] = {
#                 'hours': [],
#                 'ips': set()
#             }

#         profiles[username]['hours'].append(login_time.hour + login_time.minute/60)
#         profiles[username]['ips'].add(ip)

#     # Calculate avg and stddev login hour and convert IPs to comma string
#     for user, data in profiles.items():
#         hours = np.array(data['hours'])
#         avg_hour = np.mean(hours)
#         stddev_hour = np.std(hours)
#         ip_list = ",".join(data['ips'])
#         profiles[user] = (avg_hour, stddev_hour, ip_list)

#     return profiles

# def save_profiles_to_db(profiles):
#     conn = mysql.connector.connect(
#         host="localhost",
#         user="root",
#         password="Goutham@#2006",
#         database="security_system"
#     )
#     cursor = conn.cursor()

#     for user, (avg_hour, stddev_hour, ip_list) in profiles.items():
#         cursor.execute("""
#             INSERT INTO user_behavior_profiles (username, avg_login_hour, stddev_login_hour, known_ips)
#             VALUES (%s, %s, %s, %s)
#             ON DUPLICATE KEY UPDATE
#                 avg_login_hour=VALUES(avg_login_hour),
#                 stddev_login_hour=VALUES(stddev_login_hour),
#                 known_ips=VALUES(known_ips),
#                 last_updated=NOW()
#         """, (user, avg_hour, stddev_hour, ip_list))

#     conn.commit()
#     cursor.close()
#     conn.close()

# if __name__ == "__main__":
#     logins = get_successful_logins(30)
#     profiles = build_profiles(logins)
#     save_profiles_to_db(profiles)
#     print("User behavior profiles built and saved.")
# build_user_behavior_profiles.py

import mysql.connector
import pickle
import pandas as pd
from datetime import datetime

BEHAVIOR_MODEL_PATH = "user_behavior.pkl"

def fetch_login_history():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT username, ip_address, status, login_time
        FROM login_logs
        WHERE login_time IS NOT NULL
    """)

    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows

def build_behavior_profiles(rows):
    profiles = {}

    for r in rows:
        user = r['username']

        if user not in profiles:
            profiles[user] = {
                "ips": set(),
                "login_hours": [],
                "success": 0,
                "failed": 0
            }

        profiles[user]["ips"].add(r['ip_address'])
        profiles[user]["login_hours"].append(r['login_time'].hour)

        if r['status'] == "success":
            profiles[user]["success"] += 1
        else:
            profiles[user]["failed"] += 1

    # Convert sets to lists (pickle-safe)
    for user in profiles:
        profiles[user]["ips"] = list(profiles[user]["ips"])

    return profiles

def save_behavior_model(model):
    with open(BEHAVIOR_MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

    print("✅ User behavior model saved as user_behavior.pkl")

if __name__ == "__main__":
    rows = fetch_login_history()

    if not rows:
        print("❌ No login data found. Insert login logs first.")
    else:
        behavior_model = build_behavior_profiles(rows)
        save_behavior_model(behavior_model)
