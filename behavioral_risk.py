import mysql.connector

def check_behavioral_risk(username, login_time, ip_address):
    """
    Check if the login deviates from the user's usual behavior.
    Returns risk level: 0=LOW,1=MEDIUM,2=HIGH, and a reason string.
    """

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT avg_login_hour, stddev_login_hour, known_ips
        FROM user_behavior_profiles
        WHERE username = %s
    """, (username,))

    profile = cursor.fetchone()
    cursor.close()
    conn.close()

    if not profile:
        return 0, "No behavior profile found"

    avg_hour = profile['avg_login_hour']
    stddev_hour = profile['stddev_login_hour']
    known_ips = profile['known_ips'].split(',')

    login_hour = login_time.hour + login_time.minute/60

    # Handle wrap-around (midnight)
    hour_diff = abs(login_hour - avg_hour)
    if hour_diff > 12:
        hour_diff = 24 - hour_diff

    time_anomaly = hour_diff > (2 * stddev_hour)
    ip_anomaly = ip_address not in known_ips

    if time_anomaly and ip_anomaly:
        return 2, "Unusual login time and new IP address detected"
    elif time_anomaly or ip_anomaly:
        return 1, "Unusual login time or new IP address detected"
    else:
        return 0, "Login behavior normal"
