# import mysql.connector
# from datetime import datetime
# from difflib import SequenceMatcher

# def similarity(a, b):
#     return SequenceMatcher(None, a, b).ratio()

# conn = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="Goutham@#2006",
#     database="security_system"
# )

# cursor = conn.cursor()

# # 1️⃣ Get valid usernames (successful logins)
# cursor.execute("""
# SELECT DISTINCT username
# FROM login_logs
# WHERE status = 'success'
# """)
# valid_users = [row[0] for row in cursor.fetchall() if row[0]]

# # 2️⃣ Find brute-force candidates per IP
# cursor.execute("""
# SELECT ip_address, COUNT(*) AS attempts
# FROM login_logs
# WHERE status='failed'
# AND ip_address IS NOT NULL
# GROUP BY ip_address
# HAVING attempts >= 3
# """)

# ips = cursor.fetchall()

# for ip, attempts in ips:

#     cursor.execute("""
#     SELECT username FROM login_logs
#     WHERE status='failed' AND ip_address=%s
#     """, (ip,))
#     failed_users = [row[0] for row in cursor.fetchall() if row[0]]

#     max_similarity = 0
#     for fu in failed_users:
#         for vu in valid_users:
#             max_similarity = max(max_similarity, similarity(fu, vu))

#     if max_similarity >= 0.7:
#         risk_level = "MEDIUM"
#         reason = "Multiple failed attempts with similar usernames (likely user mistake)"
#     else:
#         risk_level = "HIGH"
#         reason = "Multiple failed attempts with random usernames (brute-force attack)"

#     cursor.execute("""
#     INSERT INTO risk_events
#     (username, ip_address, failed_attempts, risk_level, reason, event_time)
#     VALUES (%s, %s, %s, %s, %s, %s)
#     """, (
#         "MULTIPLE_USERS",
#         ip,
#         attempts,
#         risk_level,
#         reason,
#         datetime.now()
#     ))

# conn.commit()
# cursor.close()
# conn.close()

# print("Context-aware brute-force detection completed.")


import mysql.connector
from datetime import datetime
from difflib import SequenceMatcher

# ---------- Similarity Function ----------
def similar(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


# ---------- Main Detection Function ----------
def detect_bruteforce():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    # ---------- Fetch VALID users from users table ----------
    cursor.execute("SELECT DISTINCT username FROM users")
    valid_usernames = [row["username"] for row in cursor.fetchall()]

    # ---------- 1️⃣ Detect brute-force by IP ----------
    cursor.execute("""
        SELECT ip_address, COUNT(*) AS attempts
        FROM login_logs
        WHERE status = 'failed'
          AND ip_address IS NOT NULL
          AND login_time > (NOW() - INTERVAL 5 MINUTE)
        GROUP BY ip_address
        HAVING attempts >= 3
    """)
    ip_results = cursor.fetchall()

    for row in ip_results:
        ip = row["ip_address"]
        attempts = row["attempts"]

        # STRONGER RULE
        risk_level = "HIGH" if attempts >= 5 else "MEDIUM"
        reason = "Brute-force attack detected from single IP"

        cursor.execute("""
            INSERT INTO risk_events
                (username, ip_address, failed_attempts, risk_level, reason, event_time)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                failed_attempts = VALUES(failed_attempts),
                risk_level = VALUES(risk_level),
                reason = VALUES(reason),
                event_time = VALUES(event_time)
        """, (
            "MULTIPLE_USERS",
            ip,
            attempts,
            risk_level,
            reason,
            datetime.now()
        ))
        conn.commit()

    # ---------- 2️⃣ Detect brute-force by USERNAME + IP ----------
    cursor.execute("""
        SELECT username, ip_address, COUNT(*) AS attempts
        FROM login_logs
        WHERE status = 'failed'
          AND ip_address IS NOT NULL
          AND login_time > (NOW() - INTERVAL 5 MINUTE)
        GROUP BY username, ip_address
        HAVING attempts >= 3
    """)
    user_results = cursor.fetchall()

    for row in user_results:
        username = row["username"]
        ip = row["ip_address"]
        attempts = row["attempts"]

        # Compare username against REAL users
        similarities = [
            similar(username, valid_user)
            for valid_user in valid_usernames
        ]
        max_similarity = max(similarities) if similarities else 0

        # STRICTER SIMILARITY RULE
        if max_similarity >= 0.85:
            risk_level = "MEDIUM"
            reason = "Multiple failed attempts with similar usernames (likely user mistake)"
        else:
            risk_level = "HIGH"
            reason = "Multiple failed attempts with random/invalid usernames (likely brute-force attack)"

        cursor.execute("""
            INSERT INTO risk_events
                (username, ip_address, failed_attempts, risk_level, reason, event_time)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                failed_attempts = VALUES(failed_attempts),
                risk_level = VALUES(risk_level),
                reason = VALUES(reason),
                event_time = VALUES(event_time)
        """, (
            username,
            ip,
            attempts,
            risk_level,
            reason,
            datetime.now()
        ))
        conn.commit()

    cursor.close()
    conn.close()

    print("✅ Brute-force detection (last 5 minutes) completed successfully.")


# ---------- Run ----------
if __name__ == "__main__":
    detect_bruteforce()


