import sqlite3

db_path = r"D:\projects\Readro\src\backend\app\db\database\agent.db"
conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("DROP TABLE IF EXISTS Agent;")
conn.commit()
conn.close()

print("Deleted completely")