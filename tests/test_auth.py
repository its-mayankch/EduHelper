"""JWT, account ownership and session lifecycle tests."""
import os
import tempfile
import time
import unittest
from unittest.mock import patch

import jwt
from fastapi.testclient import TestClient

from eduhelper import auth, db
from eduhelper.main import app

PASSWORD = "example-test-password"
REGISTER = {"name": "Test Student", "email": "Test@example.test", "password": PASSWORD}


class AuthenticationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "EDUHELPER_DB": self.temp.name + "/auth.db", "JWT_SECRET": "",
            "COOKIE_SECURE": "false", "LLM_API_KEY": "", "TAVILY_API_KEY": "",
        })
        self.env.start()
        self.client = TestClient(app)
        self.client.__enter__()

    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.env.stop()
        self.temp.cleanup()

    def register(self, body=None):
        result = self.client.post("/api/auth/register", json=body or REGISTER)
        self.assertEqual(result.status_code, 201, result.text)
        return result

    def test_registration_password_hash_cookie_and_login(self):
        self.assertEqual(self.client.get("/api/subjects").status_code, 401)
        self.assertEqual(self.client.post("/api/subjects", json={"name": "SQL"}).status_code, 401)
        result = self.register()
        account = result.json()
        self.assertEqual(account["email"], "test@example.test")
        self.assertNotIn("password", result.text)
        cookie = result.headers["set-cookie"].lower()
        self.assertIn("httponly", cookie)
        self.assertIn("samesite=strict", cookie)
        self.assertIn("path=/api", cookie)
        token = self.client.cookies.get(auth.COOKIE)
        claims = jwt.decode(token, app.state.jwt_secret, algorithms=["HS256"],
                            issuer=auth.ISSUER, audience=auth.AUDIENCE)
        self.assertEqual(claims["sub"], account["id"])
        self.assertGreaterEqual(claims["exp"], int(time.time())+auth.SESSION_SECONDS-5)
        with db.connection() as con:
            stored = con.execute("SELECT password_hash FROM accounts").fetchone()[0]
        self.assertNotEqual(stored, PASSWORD)
        self.assertTrue(auth.verify_password(PASSWORD, stored))
        self.assertFalse(auth.verify_password("incorrect-password", stored))
        self.assertEqual(self.client.get("/api/auth/me").json(), account)
        self.assertEqual(self.client.post("/api/auth/register", json={**REGISTER, "email":"TEST@EXAMPLE.TEST"}).status_code,409)
        self.assertEqual(self.client.post("/api/auth/logout").status_code,200)
        self.assertEqual(self.client.get("/api/auth/me").status_code,401)
        self.assertEqual(self.client.post("/api/auth/login",json={"email":"test@example.test","password":"wrong"}).status_code,401)
        self.assertEqual(self.client.post("/api/auth/login",json={"email":"absent@example.test","password":"wrong"}).status_code,401)
        self.assertEqual(self.client.post("/api/auth/login",json={"email":"TEST@EXAMPLE.TEST","password":PASSWORD}).json(),account)

    def test_token_tampering_expiry_revocation_and_old_guest(self):
        account = self.register().json()
        token = self.client.cookies.get(auth.COOKIE)
        user_id=account["id"]
        claims = jwt.decode(token,app.state.jwt_secret,algorithms=["HS256"],
                            issuer=auth.ISSUER,audience=auth.AUDIENCE)
        another = TestClient(app)
        another.cookies.set("eduhelper_session",user_id)
        self.assertEqual(another.get("/api/subjects").status_code,401)
        self.assertEqual(another.get("/api/subjects",cookies={auth.COOKIE:jwt.encode(claims,"different-secret-which-is-long-enough",algorithm="HS256")}).status_code,401)
        expired = jwt.encode({**claims,"exp":int(time.time())-1},app.state.jwt_secret,algorithm="HS256")
        self.assertEqual(another.get("/api/subjects",cookies={auth.COOKIE:expired}).status_code,401)
        # A valid signature alone is not enough: the session ID must exist.
        invented = jwt.encode({**claims,"jti":"not-a-session"},app.state.jwt_secret,algorithm="HS256")
        self.assertEqual(another.get("/api/subjects",cookies={auth.COOKIE:invented}).status_code,401)
        self.assertEqual(self.client.post("/api/auth/logout").status_code,200)
        self.assertEqual(another.get("/api/subjects",cookies={auth.COOKIE:token}).status_code,401)

    def test_personal_progress_between_browsers_and_after_restart(self):
        account=self.register().json()
        subject=self.client.post("/api/subjects",json={"name":"Python"}).json()
        sid=subject["id"]
        route="/api/subjects/"+sid
        topic=self.client.get(route).json()["topics"][0]
        self.client.patch(route+"/topics/"+topic["id"],json={"completed":True})
        other=TestClient(app)
        self.assertEqual(other.post("/api/auth/register",json={**REGISTER,"email":"other@example.test"}).status_code,201)
        self.assertEqual(other.get("/api/subjects").json(),[])
        self.assertEqual(other.get(route).status_code,404)
        self.assertEqual(other.patch(route+"/topics/"+topic["id"],json={"completed":False}).status_code,404)
        # A fresh browser can log into the same account and see the saved progress.
        self.assertEqual(other.post("/api/auth/login",json={"email":account["email"],"password":PASSWORD}).status_code,200)
        self.assertEqual(other.get(route).json()["topics"][0]["completed"],1)
        token=self.client.cookies.get(auth.COOKIE)
        key=app.state.jwt_secret
        # Startup against the same database keeps the generated secret.
        with TestClient(app) as restarted:
            self.assertEqual(app.state.jwt_secret,key)
            restarted.cookies.set(auth.COOKIE,token)
            self.assertEqual(restarted.get(route).status_code,200)

    def test_invalid_credentials_csrf_and_rate_limit(self):
        r=self.client.post("/api/auth/register",json={**REGISTER,"password":"short"})
        self.assertEqual(r.status_code,422)
        self.assertNotIn('"short"',r.text)
        self.assertEqual(self.client.post("/api/auth/register",json=REGISTER,headers={"origin":"https://example.com"}).status_code,403)
        self.assertEqual(self.client.post("/api/auth/register",json=REGISTER,headers={"sec-fetch-site":"cross-site"}).status_code,403)
        with patch.object(auth,"RATE_MAX",2):
            for _ in range(2):
                self.assertEqual(self.client.post("/api/auth/login",json={"email":"wrong@example.test","password":"wrong"}).status_code,401)
            self.assertEqual(self.client.post("/api/auth/login",json={"email":"wrong@example.test","password":"wrong"}).status_code,429)
