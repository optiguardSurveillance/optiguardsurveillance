from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "super_secret_key_change_me"

DB = "deepalert.db"

# -------------------------
# DATABASE INIT
# -------------------------
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # USERS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            email TEXT UNIQUE,
            phone TEXT,
            password TEXT
        )
    """)

    # DETECTIONS TABLE
    cur.execute("""
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            source TEXT,
            image_path TEXT,
            dismissed INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("home.html")

# -------------------------
# LOGIN
# -------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        identifier = request.form.get("identifier")
        password = request.form.get("password")

        conn = sqlite3.connect(DB)
        cur = conn.cursor()
        cur.execute("""
            SELECT username, password FROM users
            WHERE username = ? OR email = ?
        """, (identifier, identifier))

        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session["user"] = user[0]
            return redirect(url_for("dashboard"))

        return "❌ Invalid login details"

    return render_template("login.html")


# -------------------------
# SIGNUP
# -------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        phone = request.form.get("phone")
        password1 = request.form.get("password")
        password2 = request.form.get("password_confirm")

        if password1 != password2:
            return "❌ Passwords do not match"

        password_hash = generate_password_hash(password1)

        try:
            conn = sqlite3.connect(DB)
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO users (username, email, phone, password)
                VALUES (?, ?, ?, ?)
            """, (username, email, phone, password_hash))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            return "❌ Username or email already exists"

    return render_template("signup.html")


# -------------------------
# DASHBOARD
# -------------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row  # ✅ This allows named columns
    cur = conn.cursor()

    cur.execute("""
        SELECT id, image_path, timestamp
        FROM detections
        ORDER BY id DESC
    """)

    detections = cur.fetchall()
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["user"],
        detections=detections
    )

@app.route("/dismiss_latest")
def dismiss_latest():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    # Delete ONLY the most recent detection
    cur.execute("""
        DELETE FROM detections
        WHERE id = (
            SELECT id FROM detections
            ORDER BY id DESC
            LIMIT 1
        )
    """)

    conn.commit()
    conn.close()

    return redirect(url_for("dashboard"))

# -------------------------
# LOGOUT
# -------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# -------------------------
# RUN
# -------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
