import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pwdlib import PasswordHash
from starlette.middleware.sessions import SessionMiddleware

load_dotenv()

app = FastAPI()

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("CARTPULSE_SECRET_KEY")
)
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "cartpulse.db"
TEMPLATES_DIR = BASE_DIR / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
password_hasher = PasswordHash.recommended()


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT UNIQUE,
                password_hash TEXT
            )
        """)
        connection.commit()
    finally:
        connection.close()


init_db()


@app.get("/")
def home():
    return {"message": "Welcome to CartPulse!"}


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": None, "success": None}
    )


@app.post("/register", response_class=HTMLResponse)
def register_user(
    request: Request,
    full_name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...)
):
    name = full_name.strip()
    email = email.strip().lower()

    if not name:
        error = "Please enter your full name."

    elif len(password) < 8:
        error = "Password must contain at least 8 characters."

    elif password != confirm_password:
        error = "Passwords do not match."

    else:
        connection = sqlite3.connect(DB_PATH)

        try:
            existing = connection.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing:
                error = "This email is already registered."

            else:
                hashed_password = password_hasher.hash(password)

                connection.execute(
                    """
                    INSERT INTO users (name, email, password_hash)
                    VALUES (?, ?, ?)
                    """,
                    (name, email, hashed_password)
                )

                connection.commit()
                error = None

        finally:
            connection.close()

    if error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": error, "success": None}
        )

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            "error": None,
            "success": "Account created successfully! You can now log in."
        }
    )

@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": None}
    )


@app.post("/login", response_class=HTMLResponse)
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...)
):
    cleaned_email = email.strip().lower()

    connection = sqlite3.connect(DB_PATH)

    try:
        user = connection.execute(
            "SELECT id, password_hash FROM users WHERE email = ?",
            (cleaned_email,)
        ).fetchone()
    finally:
        connection.close()

    if user is None or not password_hasher.verify(password, user[1]):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Invalid email or password."}
        )
    request.session["user_id"] = user[0]

    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )
@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):

    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url="/login", status_code=303)

    connection = sqlite3.connect(DB_PATH)

    try:
        user = connection.execute(
            "SELECT name FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()
    finally:
        connection.close()

    if user is None:
        request.session.clear()
        return RedirectResponse(url="/login", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"name": user[0]}
    )


@app.post("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)