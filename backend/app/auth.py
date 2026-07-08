"""
Basic authentication for the demo application.

This intentionally avoids extra third-party dependencies for the token
mechanism: it implements a minimal, HMAC-SHA256-signed, base64url-encoded
token (structurally similar to a JWT) using only the Python standard
library, so auth works even in restricted environments. For a real
deployment, swap this for a vetted library (e.g. `python-jose` or
`authlib`) and a real user store (e.g. a database with hashed passwords
managed via `passlib`).

Demo credentials (change immediately for anything beyond local demo use):
    username: admin
    password: inventory123
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Optional

from . import config

# --- demo user store -------------------------------------------------------
# username -> (salt, pbkdf2_hash)
def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


_DEMO_SALT = b"static-demo-salt-do-not-reuse-in-prod"
_USERS = {
    "admin": {
        "display_name": "Inventory Planner",
        "password_hash": _hash_password("inventory123", _DEMO_SALT),
    }
}


def verify_credentials(username: str, password: str) -> bool:
    user = _USERS.get(username)
    if not user:
        return False
    candidate = _hash_password(password, _DEMO_SALT)
    return hmac.compare_digest(candidate, user["password_hash"])


def get_display_name(username: str) -> Optional[str]:
    user = _USERS.get(username)
    return user["display_name"] if user else None


# --- token issuing / verification -------------------------------------------
def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _b64decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _sign(payload_b64: str) -> str:
    signature = hmac.new(config.SECRET_KEY.encode(), payload_b64.encode(), hashlib.sha256).digest()
    return _b64encode(signature)


def create_token(username: str) -> str:
    payload = {"sub": username, "iat": int(time.time()), "exp": int(time.time()) + config.TOKEN_TTL_SECONDS}
    payload_b64 = _b64encode(json.dumps(payload).encode())
    signature = _sign(payload_b64)
    return f"{payload_b64}.{signature}"


class InvalidTokenError(Exception):
    pass


def verify_token(token: str) -> dict:
    try:
        payload_b64, signature = token.split(".")
    except ValueError:
        raise InvalidTokenError("Malformed token")

    expected_signature = _sign(payload_b64)
    if not hmac.compare_digest(signature, expected_signature):
        raise InvalidTokenError("Signature mismatch")

    payload = json.loads(_b64decode(payload_b64))
    if payload.get("exp", 0) < time.time():
        raise InvalidTokenError("Token expired")

    return payload
