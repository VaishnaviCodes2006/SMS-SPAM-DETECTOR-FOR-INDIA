import os
import secrets
import sqlite3

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import query
from model import predict, train

MAX_CHARS = 2000
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
KEY_FILE = os.path.join(app.root_path, "secret.key")
if not os.path.exists(KEY_FILE):
    with open(KEY_FILE, "w") as f:
        f.write(secrets.token_hex(32))
with open(KEY_FILE) as f:
    app.secret_key = f.read()
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
model = train()  # trains once at startup, takes a few seconds at most


def check(message):
    if not isinstance(message, str) or not message.strip():
        return None, "Enter a message to check."
    if len(message) > MAX_CHARS:
        return None, f"Keep the message under {MAX_CHARS} characters."
    return predict(model, message), None


def csrf_token():
    return session.setdefault("csrf", secrets.token_hex(16))


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def check_csrf():
    if request.method == "POST" and request.endpoint != "api_predict":
        if request.form.get("csrf") != session.get("csrf") or not session.get("csrf"):
            abort(400, "Your page expired. Go back, refresh and try again.")


def start_session(username):
    session.clear()
    session["user"] = username
    query("INSERT INTO logins (username) VALUES (?)", (username,))
    return redirect(url_for("index"))


@app.route("/signup", methods=["GET", "POST"])
def signup():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        if not 3 <= len(username) <= 30 or len(password) < 8:
            error = "Use a username of 3 to 30 characters and a password of at least 8."
        else:
            try:
                query("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                      (username, generate_password_hash(password)))
                return start_session(username)
            except sqlite3.IntegrityError:
                error = "That username is taken."
    return render_template("auth.html", title="Create account", signup=True, error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        row = query("SELECT password_hash FROM users WHERE username = ?", (username,))
        if row and check_password_hash(row[0][0], request.form.get("password", "")):
            return start_session(username)
        error = "Wrong username or password."
    return render_template("auth.html", title="Sign in", signup=False, error=error)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/", methods=["GET", "POST"])
def index():
    message, result, error = "", None, None
    if request.method == "POST":
        if "user" not in session:
            return redirect(url_for("login"))
        message = request.form.get("message", "").replace("\r\n", "\n")
        result, error = check(message)
    return render_template("index.html", message=message, result=result, error=error, max_chars=MAX_CHARS)


@app.post("/api/predict")
def api_predict():
    if "user" not in session:
        return jsonify(error="Sign in first."), 401
    body = request.get_json(silent=True)
    result, error = check(body.get("message") if isinstance(body, dict) else None)
    if error:
        return jsonify(error=error), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run()
