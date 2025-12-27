import mysql.connector

def show():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Goutham@#2006",
        database="security_system"
    )
    cursor = conn.cursor(dictionary=True)

    print("\n🔐 CEO SECURITY MONITORING PANEL\n")

    # Summary
    cursor.execute("SELECT COUNT(*) AS total FROM login_logs")
    total_logins = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS failed FROM login_logs WHERE status='failed'")
    failed_logins = cursor.fetchone()["failed"]

    cursor.execute("SELECT COUNT(*) AS highrisk FROM risk_events WHERE risk_level='HIGH'")
    high_risk = cursor.fetchone()["highrisk"]

    print(f"Total Logins      : {total_logins}")
    print(f"Failed Attempts   : {failed_logins}")
    print(f"High Risk Events  : {high_risk}")

    print("\n📄 RECENT LOGIN ACTIVITY")
    print("-" * 75)

    cursor.execute("""
        SELECT username, status, ip_address, login_time
        FROM login_logs
        ORDER BY login_time DESC
        LIMIT 15
    """)

    rows = cursor.fetchall()
    for r in rows:
        print(f"{r['username']:<15} {r['status']:<8} {str(r['ip_address']):<15} {r['login_time']}")

    print("\n🚨 DETECTED RISK EVENTS")
    print("-" * 75)

    cursor.execute("""
        SELECT username, ip_address, failed_attempts, risk_level, reason, event_time
        FROM risk_events
        ORDER BY event_time DESC
    """)

    risks = cursor.fetchall()

    if not risks:
        print("No risk events detected.")
    else:
        for r in risks:
            print(
                f"{r['username']:<15} {r['ip_address']:<15} "
                f"{r['failed_attempts']}  {r['risk_level']:<6} "
                f"{r['reason']}  {r['event_time']}"
            )

    cursor.close()
    conn.close()
