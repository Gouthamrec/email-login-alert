import mysql.connector
import pandas as pd
from datetime import datetime, timedelta

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Goutham@#2006",
    database="security_system"
)

query = """
SELECT username, status, ip_address, login_time
FROM login_logs
WHERE login_time >= NOW() - INTERVAL 5 MINUTE
"""

df = pd.read_sql(query, conn)
conn.close()

# Feature Engineering
features = []

for ip, group in df.groupby("ip_address"):
    failed = sum(group["status"] == "failed")
    success = sum(group["status"] == "success")
    unique_users = group["username"].nunique()
    time_span = (group["login_time"].max() - group["login_time"].min()).seconds

    features.append({
        "failed_count": failed,
        "success_count": success,
        "unique_usernames": unique_users,
        "time_span": time_span,
        "label": "HIGH" if failed >= 10 else "MEDIUM" if failed >= 5 else "LOW"
    })

ml_df = pd.DataFrame(features)
ml_df.to_csv("ml_training_data.csv", index=False)

print("✅ ML dataset created")
