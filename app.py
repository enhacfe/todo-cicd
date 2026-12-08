import os

import psycopg
from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)


def get_db():
    conn = psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        dbname=os.getenv("DB_NAME", "todo"),
        user=os.getenv("DB_USER", "todo"),
        password=os.getenv("DB_PASSWORD", ""),
        connect_timeout=3,
    )
    conn.execute(
        "CREATE TABLE IF NOT EXISTS tasks "
        "(id SERIAL PRIMARY KEY, title VARCHAR(200) NOT NULL)"
    )
    return conn


@app.get("/")
def index():
    with get_db() as conn:
        tasks = conn.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
    return render_template("index.html", tasks=tasks)


@app.post("/add")
def add():
    title = request.form.get("title", "").strip()[:200]
    if title:
        with get_db() as conn:
            conn.execute("INSERT INTO tasks (title) VALUES (%s)", (title,))
    return redirect(url_for("index"))


@app.post("/delete/<int:task_id>")
def delete(task_id):
    with get_db() as conn:
        conn.execute("DELETE FROM tasks WHERE id = %s", (task_id,))
    return redirect(url_for("index"))


@app.get("/health")
def health():
    with get_db() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}
