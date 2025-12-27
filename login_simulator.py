
# import mysql.connector
# from datetime import datetime
# import socket

# # 🔹 Connect to ORGANIZATION DB
# org_conn = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="Goutham@#2006",
#     database="organization_db"
# )
# org_cursor = org_conn.cursor(dictionary=True)

# # 🔹 Connect to SECURITY DB
# sec_conn = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="Goutham@#2006",
#     database="security_system"
# )
# sec_cursor = sec_conn.cursor()

# username = input("Enter username: ")
# password = input("Enter password: ")

# # 🔹 Check credentials from organization DB
# org_cursor.execute("""
# SELECT * FROM employees
# WHERE username=%s AND password=%s AND status='active'
# """, (username, password))

# user = org_cursor.fetchone()

# ip_address = socket.gethostbyname(socket.gethostname())
# login_time = datetime.now()

# if user:
#     status = "success"
#     print(f"Login successful! Role: {user['role']}")
# else:
#     status = "failed"
#     print("Login failed")

# # 🔹 Log into security system
# sec_cursor.execute("""
# INSERT INTO login_logs (username, login_time, status, ip_address)
# VALUES (%s, %s, %s, %s)
# """, (username, login_time, status, ip_address))

# sec_conn.commit()

# org_cursor.close()
# sec_cursor.close()
# org_conn.close()
# sec_conn.close()
import mysql.connector
from datetime import datetime
import socket
import requests

# ---------------- ROLE PERMISSIONS ----------------
ROLE_PERMISSIONS = {
    "CEO": ["ALL"],
    "MD": ["ALL"],
    "CTO": ["SECURITY", "TECH"],
    "COO": ["OPERATIONS"],
    "PM": ["PRODUCT"],
    "TL": ["TEAM"],
    "DEV": ["CODE"],
    "QA": ["TEST"],
    "HR": ["EMPLOYEE"],
    "INTERN": ["BASIC"]
}

# ---------------- DB CONNECTIONS ----------------
# Organization DB (Authentication)
org_conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Goutham@#2006",
    database="organization_db"
)
org_cursor = org_conn.cursor(dictionary=True)

# Security DB (Logging)
sec_conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Goutham@#2006",
    database="security_system"
)
sec_cursor = sec_conn.cursor()

# ---------------- USER INPUT ----------------
username = input("Username: ")
password = input("Password: ")

# ---------------- AUTHENTICATION ----------------
org_cursor.execute("""
SELECT * FROM employees
WHERE username=%s AND password=%s AND status='active'
""", (username, password))

user = org_cursor.fetchone()

# ---------------- GET PUBLIC IP & LOCATION ----------------
def get_public_ip():
    try:
        response = requests.get('https://api.ipify.org?format=json', timeout=5)
        return response.json()['ip']
    except:
        return socket.gethostbyname(socket.gethostname())

def get_location(ip):
    try:
        response = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        data = response.json()
        if data['status'] == 'success':
            return f"{data['city']}, {data['regionName']}, {data['country']}"
        return "Unknown Location"
    except:
        return "Unknown Location"

ip_address = get_public_ip()
location = get_location(ip_address)
login_time = datetime.now()

# ---------------- LOGIN RESULT ----------------
if user:
    status = "success"
    role = user["role"]

    print("\n✅ Login Successful")
    print("Role:", role)
    print("Location:", location)

    permissions = ROLE_PERMISSIONS.get(role, [])
    print("Permissions:", permissions)

    # RBAC OUTPUT (Demo Friendly)
    if "ALL" in permissions:
        print("Access Level: FULL SYSTEM ACCESS")
    elif "SECURITY" in permissions:
        print("Access Level: SECURITY DASHBOARD")
    elif "EMPLOYEE" in permissions:
        print("Access Level: EMPLOYEE MANAGEMENT")
    else:
        print("Access Level: LIMITED ACCESS")

else:
    status = "failed"
    print("\n❌ Login Failed")

# ---------------- LOG INTO SECURITY SYSTEM ----------------
sec_cursor.execute("""
INSERT INTO login_logs (username, login_time, status, ip_address, location)
VALUES (%s, %s, %s, %s, %s)
""", (username, login_time, status, ip_address, location))

sec_conn.commit()

# ---------------- CLOSE CONNECTIONS ----------------
org_cursor.close()
sec_cursor.close()
org_conn.close()
sec_conn.close()
