import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Goutham@#2006",
    database="security_system"
)

print("Connected to MySQL")

conn.close()
