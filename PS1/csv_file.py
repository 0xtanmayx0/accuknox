import sqlite3
import csv

database = sqlite3.connect("users.db")
cur = database.cursor()
cur.execute(
    """CREATE TABLE IF NOT EXISTS users(
    name TEXT,
    email TEXT PRIMARY KEY)"""
)

with open("users.csv",mode="r", newline="", encoding="utf-8") as file:
    read = csv.DictReader(file)
    for r in read:
        name = r["name"]
        email = r["email"]
        cur.execute("INSERT OR IGNORE INTO users(name, email) VALUES(?,?)",(name, email,))

cur.execute("SELECT * FROM users ")
infos = cur.fetchall()
for name, email in infos:
    print(f"Name: {name}, Email: {email} ")

database.commit()
database.close()