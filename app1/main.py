from fastapi import FastAPI, Form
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

# ---- CREATE TABLE ----
cur.execute("""
CREATE TABLE IF NOT EXISTS names (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL
)
""")
conn.commit()

# ---- UI ----
@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h2>Add Name</h2>
    <form method="post" action="/add">
        <input name="name" placeholder="Enter name" required />
        <button type="submit">Add</button>
    </form>

    <h2>Update Name</h2>
    <form method="post" action="/update">
        <input name="id" placeholder="ID" required />
        <input name="name" placeholder="New name" required />
        <button type="submit">Update</button>
    </form>

    <h2>Delete Name</h2>
    <form method="post" action="/delete">
        <input name="id" placeholder="ID" required />
        <button type="submit">Delete</button>
    </form>
    """

# ---- CREATE ----
@app.post("/add")
def add_name(name: str = Form(...)):
    cur.execute("INSERT INTO names (name) VALUES (%s)", (name,))
    conn.commit()
    return {"status": "name added"}

# ---- UPDATE ----
@app.post("/update")
def update_name(id: int = Form(...), name: str = Form(...)):
    cur.execute("UPDATE names SET name=%s WHERE id=%s", (name, id))
    conn.commit()
    return {"status": "name updated"}

# ---- DELETE ----
@app.post("/delete")
def delete_name(id: int = Form(...)):
    cur.execute("DELETE FROM names WHERE id=%s", (id,))
    conn.commit()
    return {"status": "name deleted"}

