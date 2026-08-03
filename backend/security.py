"""
Utilidades de autenticación: hashing de contraseñas (PBKDF2, sin
dependencias extra) y manejo de sesiones por token simple guardadas en la
tabla `sessions`.
"""
import hashlib
import secrets
from typing import Optional

from fastapi import Header, HTTPException

from db import get_db


def hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()
    return digest, salt


def verify_password(password: str, salt: str, expected_hash: str) -> bool:
    digest, _ = hash_password(password, salt)
    return secrets.compare_digest(digest, expected_hash)


def create_session(user_id: int) -> str:
    token = secrets.token_hex(24)
    conn = get_db()
    conn.execute(
        "INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user_id)
    )
    conn.commit()
    conn.close()
    return token


def get_current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No autenticado")
    token = authorization.removeprefix("Bearer ").strip()

    conn = get_db()
    row = conn.execute(
        """
        SELECT users.* FROM sessions
        JOIN users ON users.id = sessions.user_id
        WHERE sessions.token = ?
        """,
        (token,),
    ).fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=401, detail="Sesión inválida o expirada")
    return dict(row)
