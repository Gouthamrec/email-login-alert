# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# SMTP_SERVER = "smtp.gmail.com"
# SMTP_PORT = 587

# SENDER_EMAIL = "gouthamrajendran06@gmail.com"      # change
# SENDER_PASSWORD = "Goutham@#2006"    # change
# ADMIN_EMAIL = "murugadasharish2006@gmail.com"           # receiver

# def send_risk_email(risk_level, reasons, features, time):
#     subject = f"🚨 SECURITY ALERT: HIGH RISK LOGIN DETECTED"

#     body = f"""
#     SECURITY ALERT 🚨

#     Time: {time}

#     Risk Level: {risk_level}

#     Features:
#     - Failed Logins: {features[0]}
#     - Successful Logins: {features[1]}
#     - Unique Users: {features[2]}
#     - Time Span: {features[3]} seconds

#     Reasons:
#     - {"; ".join(reasons)}

#     Immediate attention required.
#     """

#     msg = MIMEMultipart()
#     msg["From"] = SENDER_EMAIL
#     msg["To"] = ADMIN_EMAIL
#     msg["Subject"] = subject

#     msg.attach(MIMEText(body, "plain"))

#     try:
#         server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
#         server.starttls()
#         server.login(SENDER_EMAIL, SENDER_PASSWORD)
#         server.send_message(msg)
#         server.quit()
#         print("📧 ALERT EMAIL SENT SUCCESSFULLY")
#     except Exception as e:
#         print("❌ Email failed:", e)
# import smtplib
# from email.mime.text import MIMEText
# from email.mime.multipart import MIMEMultipart

# def send_email_alert(subject, body, to_email):
#     print("Starting to send email...")
#     from_email = "gouthamrajendran06@gmail.com"  # Replace with your Gmail address
#     password = "rsjk rqqk lsem vvlf"       # Replace with your Gmail App Password

#     msg = MIMEMultipart()
#     msg['From'] = from_email
#     msg['To'] = to_email
#     msg['Subject'] = subject

#     msg.attach(MIMEText(body, 'plain'))

#     try:
#         server = smtplib.SMTP('smtp.gmail.com', 587)
#         server.starttls()
#         server.login(from_email, password)
#         text = msg.as_string()
#         server.sendmail(from_email, to_email, text)
#         server.quit()
#         print("Email sent successfully")
#     except Exception as e:
#         print(f"Failed to send email: {e}")

# if __name__ == "__main__":
#     send_email_alert(
#         "Risk Alert: High Risk Login Detected",
#         "A high risk login event has been detected on your system.",
#         "recipient@example.com"  # Replace with the recipient email
#     )
import mysql.connector
import pickle
import time
from datetime import datetime
import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ---------------- PATHS ----------------
MODEL_PATH = "risk_model.pkl"
BEHAVIOR_MODEL_PATH = "user_behavior.pkl"

# ---------------- EMAIL CONFIG ----------------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

SENDER_EMAIL = "gouthamrajendran06@gmail.com"       # Your Gmail
SENDER_PASSWORD = "rsjk rqqk lsem vvlf"              # Your Gmail App Password
RECEIVER_EMAIL = "murugadasharish2006@gmail.com"    # Receiver email

# ---------------- DATABASE FETCH ----------------
def fetch_recent_login_data(minutes=5):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",   # Your MySQL password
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

# ---------------- BEHAVIOR ANOMALY DETECTION ----------------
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
        password="Goutham@#2006",   # Your MySQL password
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
        "; ".join(reasons) if reasons else "No specific anomaly detected",
        datetime.now()
    ))

    conn.commit()
    cursor.close()
    conn.close()

# ---------------- EMAIL ALERT ----------------
def send_risk_email(risk_level, reasons, features):
    msg = MIMEMultipart()
    msg["Subject"] = f"🚨 SECURITY ALERT – RISK LEVEL {risk_level}"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECEIVER_EMAIL

    body = f"""
🚨 SECURITY RISK DETECTED 🚨

Risk Level : {risk_level}

Failed Attempts : {features[0]}
Successful Logins : {features[1]}
Unique Users : {features[2]}
Time Span : {features[3]:.2f} seconds

Reasons:
""" + "\n".join(f"- {r}" for r in reasons)

    msg.attach(MIMEText(body, 'plain'))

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
                print(f"[{datetime.now()}] No login activity.")
                time.sleep(interval)
                continue

            df = pd.DataFrame([features],
                columns=["failed_count", "success_count",
                         "unique_usernames", "time_span"])

            risk_level = int(risk_model.predict(df)[0])

            reasons = set()

            # SYSTEM LEVEL REASONS
            if features[0] >= 10:
                reasons.add("High number of failed login attempts")

            if features[2] >= 5:
                reasons.add("Multiple usernames attacked")

            if features[3] < 10 and features[0] > 5:
                reasons.add("Rapid login failures (possible brute-force pattern)")

            # USER BEHAVIOR REASONS
            for row in rows:
                for r in detect_behavior_anomalies(row, behavior_model):
                    reasons.add(r)

            reasons = list(reasons)

            print(f"\n[{datetime.now()}]")
            print("Risk Level:", risk_level)
            print("Reasons:")
            for r in reasons:
                print(" -", r)

            save_risk_event(risk_level, features, reasons)

            # 🚨 SEND EMAIL AUTOMATICALLY FOR HIGH RISK ONLY
            if risk_level == 2:
                send_risk_email(risk_level, reasons, features)

            time.sleep(interval)

    except KeyboardInterrupt:
        print("\nMonitoring stopped")

# ---------------- MAIN ----------------
if __name__ == "__main__":
    monitor()
