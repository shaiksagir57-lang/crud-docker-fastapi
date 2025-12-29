from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import psycopg2
import time
from psycopg2.extras import RealDictCursor

app = FastAPI()

# ---- DB CONNECTION WITH RETRY ----
def get_db_connection():
    while True:
        try:
            conn = psycopg2.connect(
                host="db",
                database="namesdb",
                user="postgres",
                password="postgres"
            )
            return conn
        except psycopg2.OperationalError:
            print("⏳ Waiting for PostgreSQL...")
            time.sleep(2)

conn = get_db_connection()
cur = conn.cursor(cursor_factory=RealDictCursor)

@app.get("/", response_class=HTMLResponse)
def show_names():
    cur.execute("SELECT * FROM names ORDER BY id")
    rows = cur.fetchall()

    html = "<h2>Names List</h2><table border='1'>"
    html += "<tr><th>ID</th><th>Name</th></tr>"

    for row in rows:
        html += f"<tr><td>{row['id']}</td><td>{row['name']}</td></tr>"

    html += "</table>"
    return html

