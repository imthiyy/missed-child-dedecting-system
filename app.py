from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os
from werkzeug.utils import secure_filename
from datetime import datetime

# AI imports
from models.face_recognizer import recognize_face

# ---------------- APP CONFIG ----------------
app = Flask(__name__)
app.secret_key = "tn_gov_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database", "system.db")

UPLOAD_CHILD = os.path.join("static", "uploads")
UPLOAD_VIDEO = os.path.join("static", "videos")

os.makedirs(UPLOAD_CHILD, exist_ok=True)
os.makedirs(UPLOAD_VIDEO, exist_ok=True)

# ---------------- DB CONNECTION ----------------
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()
        conn.close()

        if user:
            session["user_email"] = user["email"]
            session["role"] = user["role"]
            return redirect("/user")

        return "❌ Invalid login credentials"

    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- DASHBOARD ----------------
@app.route("/user")
def user_dashboard():
    if "user_email" not in session:
        return redirect("/")
    return render_template("user_dashboard.html")

# ---------------- REGISTER MISSING CHILD ----------------
@app.route("/register_child", methods=["GET", "POST"])
def register_child():
    if "user_email" not in session:
        return redirect("/")

    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        last_seen = request.form["last_seen"]
        photo = request.files["photo"]

        filename = secure_filename(photo.filename)
        photo_path = os.path.join(UPLOAD_CHILD, filename)
        photo.save(photo_path)

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO missing_children
            (name, age, gender, last_seen, photo_path, status, registered_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            name, age, gender, last_seen,
            photo_path, "Missing",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        conn.close()

        return redirect("/user")

    return render_template("register_child.html")

# ---------------- ADD CCTV VIDEO ----------------
@app.route("/add_camera", methods=["GET", "POST"])
def add_camera():
    if "user_email" not in session:
        return redirect("/")

    if request.method == "POST":
        camera_name = request.form["camera_name"]
        location = request.form["location"]
        video = request.files["video"]

        filename = secure_filename(video.filename)
        video_path = os.path.join(UPLOAD_VIDEO, filename)
        video.save(video_path)

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO cameras (camera_name, location, video_path, status)
            VALUES (?, ?, ?, ?)
        """, (camera_name, location, video_path, "Ready"))
        conn.commit()
        conn.close()

        return redirect("/user")

    return render_template("add_camera.html")

# ---------------- VIEW CAMERAS ----------------
@app.route("/cameras")
def cameras():
    if "user_email" not in session:
        return redirect("/")

    conn = get_db_connection()
    cameras = conn.execute("SELECT * FROM cameras").fetchall()
    conn.close()

    return render_template("camera_list.html", cameras=cameras)

# ---------------- START SEARCH ----------------
@app.route("/start_search/<int:camera_id>")
def start_search(camera_id):
    if "user_email" not in session:
        return redirect("/")

    conn = get_db_connection()

    camera = conn.execute(
        "SELECT * FROM cameras WHERE camera_id=?",
        (camera_id,)
    ).fetchone()

    child = conn.execute(
        "SELECT * FROM missing_children WHERE status='Missing' ORDER BY child_id DESC LIMIT 1"
    ).fetchone()

    if not child:
        conn.close()
        return "✅ No active missing child cases."

    found, snapshot = recognize_face(
        camera["video_path"],
        child["photo_path"],
        child["child_id"],
        camera["camera_name"],
        camera["location"]
    )

    if found:
        conn.execute("""
            INSERT INTO alerts (child_id, camera_name, location, time, snapshot_path)
            VALUES (?, ?, ?, ?, ?)
        """, (
            child["child_id"],
            camera["camera_name"],
            camera["location"],
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            snapshot
        ))
        conn.commit()
        message = "🚨 ALERT: Possible match detected!"
    else:
        message = "✅ Search completed. No match found."

    conn.close()

    return render_template(
        "search_result.html",
        message=message,
        snapshot=snapshot
    )

# ---------------- ALERTS ----------------
@app.route("/alerts")
def alerts():
    if "user_email" not in session:
        return redirect("/")

    conn = get_db_connection()
    alerts = conn.execute("SELECT * FROM alerts").fetchall()
    conn.close()

    return render_template("alerts.html", alerts=alerts)

# ---------------- MARK FOUND ----------------
@app.route("/mark_found/<int:child_id>")
def mark_found(child_id):
    conn = get_db_connection()
    conn.execute(
        "UPDATE missing_children SET status='Found' WHERE child_id=?",
        (child_id,)
    )
    conn.commit()
    conn.close()
    return redirect("/alerts")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=False)
