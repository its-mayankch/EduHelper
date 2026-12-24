"""Account registration and signed JWT sessions for the local web app."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time

import jwt
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr

from . import db

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
COOKIE = "eduhelper_auth"
SESSION_SECONDS = 24 * 60 * 60
ISSUER = "eduhelper"
AUDIENCE = "eduhelper-web"
MIN_PASSWORD = 12
RATE_WINDOW = 600
RATE_MAX = 20


def signing_key():
    """Use a configured secret or persist a random local key in this database."""
    configured = os.getenv("JWT_SECRET", "").strip()
    if configured:
        if len(configured.encode()) < 32:
            raise RuntimeError("JWT_SECRET must contain at least 32 bytes.")
        return configured
    with db.connection() as con:
        con.execute("INSERT OR IGNORE INTO app_settings(key,value) VALUES('jwt_secret',?)",
                    (secrets.token_hex(32),))
        return con.execute("SELECT value FROM app_settings WHERE key='jwt_secret'").fetchone()[0]


def secure_cookie():
    return os.getenv("COOKIE_SECURE", "false").lower() == "true"


def _derive(password, salt):
    # scrypt's memory and CPU cost slows password guessing after a database leak.
    return hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**15, r=8, p=3,
                          maxmem=64 * 1024 * 1024, dklen=32)


def hash_password(password):
    salt = secrets.token_bytes(16)
    return "scrypt$" + salt.hex() + "$" + _derive(password, salt).hex()


def verify_password(password, stored):
    try:
        method, salt, expected = stored.split("$")
        if method != "scrypt":
            return False
        return hmac.compare_digest(_derive(password, bytes.fromhex(salt)), bytes.fromhex(expected))
    except (ValueError, TypeError, AttributeError):
        return False


def normalized_email(email):
    email = email.strip().casefold()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254:
        raise HTTPException(400, "Enter a valid email address.")
    return email


class LoginIn(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: SecretStr = Field(min_length=1, max_length=128)


class RegisterIn(LoginIn):
    name: str = Field(min_length=2, max_length=80)
    password: SecretStr = Field(min_length=MIN_PASSWORD, max_length=128)


def rate_limit(request):
    """Bound password-hash attempts from one client in a fixed time window."""
    host = request.client.host if request.client else "unknown"
    # No raw client addresses are stored.
    bucket = hmac.new(request.app.state.jwt_secret.encode(), host.encode(), hashlib.sha256).hexdigest()
    now = int(time.time())
    with db.connection() as con:
        con.execute("BEGIN IMMEDIATE")
        con.execute("DELETE FROM auth_throttle WHERE window_start <= ?", (now - RATE_WINDOW,))
        row = con.execute("SELECT attempts FROM auth_throttle WHERE bucket=?", (bucket,)).fetchone()
        if row and row["attempts"] >= RATE_MAX:
            raise HTTPException(429, "Too many sign-in attempts. Try again in a few minutes.",
                                headers={"Retry-After": str(RATE_WINDOW)})
        con.execute("""INSERT INTO auth_throttle(bucket,window_start,attempts) VALUES(?,?,1)
                       ON CONFLICT(bucket) DO UPDATE SET attempts=attempts+1""", (bucket, now))


def _decode(request):
    token = request.cookies.get(COOKIE)
    if not token:
        return None
    try:
        claims = jwt.decode(token, request.app.state.jwt_secret, algorithms=["HS256"],
                            issuer=ISSUER, audience=AUDIENCE,
                            options={"require": ["sub", "jti", "iat", "exp", "iss", "aud"]})
        if not isinstance(claims["sub"], str) or not isinstance(claims["jti"], str):
            return None
        return claims
    except jwt.PyJWTError:
        return None


def authenticated_user(request):
    claims = _decode(request)
    if not claims:
        return None
    with db.connection() as con:
        user = con.execute("""SELECT a.student_id AS id,a.name,a.email FROM accounts a
            JOIN auth_sessions s ON s.student_id=a.student_id
            WHERE a.student_id=? AND s.id=? AND s.expires_at>?""",
            (claims["sub"], claims["jti"], int(time.time()))).fetchone()
    return dict(user) if user else None


def _revoke(request):
    claims = _decode(request)
    if claims:
        with db.connection() as con:
            con.execute("DELETE FROM auth_sessions WHERE id=? AND student_id=?",
                        (claims["jti"], claims["sub"]))


def _start_session(request, response, user):
    _revoke(request)
    now = int(time.time())
    jti = secrets.token_hex(32)
    expires = now + SESSION_SECONDS
    token = jwt.encode({"sub": user["id"], "jti": jti, "iat": now, "exp": expires,
                        "iss": ISSUER, "aud": AUDIENCE}, request.app.state.jwt_secret,
                       algorithm="HS256")
    with db.connection() as con:
        con.execute("DELETE FROM auth_sessions WHERE expires_at<=?", (now,))
        con.execute("INSERT INTO auth_sessions(id,student_id,expires_at) VALUES(?,?,?)",
                    (jti, user["id"], expires))
    response.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, httponly=True,
                        samesite="strict", secure=secure_cookie(), path="/api")
    # The old, unsigned guest cookie is never trusted for account access.
    response.delete_cookie("eduhelper_session", path="/")
    return user


@router.post("/register", status_code=201)
def register(body: RegisterIn, request: Request, response: Response):
    rate_limit(request)
    email = normalized_email(body.email)
    name = body.name.strip()
    if len(name) < 2:
        raise HTTPException(400, "Enter your name.")
    password = hash_password(body.password.get_secret_value())
    student_id = db.uid()
    try:
        with db.connection() as con:
            con.execute("INSERT INTO students(id) VALUES(?)", (student_id,))
            con.execute("INSERT INTO accounts(student_id,name,email,password_hash) VALUES(?,?,?,?)",
                        (student_id, name, email, password))
    except sqlite3.IntegrityError as exc:
        raise HTTPException(409, "Unable to create this account. Try signing in instead.") from exc
    return _start_session(request, response, {"id": student_id, "name": name, "email": email})


@router.post("/login")
def login(body: LoginIn, request: Request, response: Response):
    rate_limit(request)
    email = normalized_email(body.email)
    with db.connection() as con:
        row = con.execute("SELECT * FROM accounts WHERE email=?", (email,)).fetchone()
    password = body.password.get_secret_value()
    # Do the same costly derivation for unknown accounts to reduce timing leakage.
    stored = row["password_hash"] if row else "scrypt$" + "00"*16 + "$" + "00"*32
    if not verify_password(password, stored) or row is None:
        raise HTTPException(401, "Incorrect email or password.")
    return _start_session(request, response, {"id": row["student_id"], "name": row["name"], "email": row["email"]})


@router.get("/me")
def me(request: Request):
    return request.state.user


@router.post("/logout")
def logout(request: Request, response: Response):
    _revoke(request)
    response.delete_cookie(COOKIE, path="/api", httponly=True, secure=secure_cookie(), samesite="strict")
    response.delete_cookie("eduhelper_session", path="/")
    return {"logged_out": True}
