import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Goutham@#2006",
    database="security_system"
)

cursor = conn.cursor()

# Check if table exists and show its structure
cursor.execute("DESCRIBE login_logs")
columns = cursor.fetchall()

print("login_logs table structure:")
print("-" * 50)
for col in columns:
    print(f"Column: {col[0]}, Type: {col[1]}, Null: {col[2]}, Key: {col[3]}")

cursor.close()
conn.close()
