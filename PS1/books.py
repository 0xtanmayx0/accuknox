import requests
import sqlite3
import sys

url = "https://openlibrary.org/search.json?q=python&limit=10"

try:
    request = requests.get(url, timeout=10)
    request.raise_for_status()
    data = request.json()
except requests.RequestException as e:
    print(f"Error Fetching Data: {e} ")
    sys.exit(1)

docs = data["docs"]
database = sqlite3.connect("books.db")
cur = database.cursor()
cur.execute(
    """CREATE TABLE IF NOT EXISTS books(
    author TEXT,
    title TEXT,
    pub_year INT,
    key TEXT PRIMARY KEY)"""
)

for doc in docs:
    author_list = doc.get("author_name", ["Not Specified"])
    author = ", ".join(author_list)
    title = doc.get("title", "Not-Specified")
    publish_year = doc.get("first_publish_year")
    key = doc.get("key")
    cur.execute("INSERT OR IGNORE INTO books(author, title, pub_year,key) VALUES(?,?,?,?)",(author, title,publish_year,key,))

cur.execute("SELECT * FROM books ORDER BY key")
info = cur.fetchall()
for author,title, pub_year,key in info:
    print(f"Author: {author}, Title: {title}, Publication Year: {pub_year}")

database.commit()
database.close()
