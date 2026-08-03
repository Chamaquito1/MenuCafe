"""
NERO Cafetería — Backend (FastAPI)

Sirve la API (login por FaceID simplificado / contraseña, menú, pedidos,
perfil) y también el frontend estático (los HTML convertidos desde los
mockups de Stitch) en un solo proceso, para no tener que lidiar con CORS.

Cómo correrlo:
    cd backend
    python -m venv venv && source venv/bin/activate   (opcional pero recomendado)
    pip install -r requirements.txt
    uvicorn main:app --reload

Luego abre http://localhost:8000  (redirige a /app/login.html)
"""
from pathlib import Path
from typing import List, Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from db import get_db, init_db
from face_utils import MATCH_THRESHOLD, average_fingerprint, hamming_distance
from security import create_session, get_current_user, hash_password, verify_password

BASE_DIR = Path(__file__).parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"

app = FastAPI(title="NERO Cafetería API")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


# ------------------------------------------------------------------ #
# Esquemas
# ------------------------------------------------------------------ #
class LoginPasswordIn(BaseModel):
    username: str
    password: str


class ProfileUpdateIn(BaseModel):
    avatar_url: Optional[str] = None


class OrderItemIn(BaseModel):
    menu_item_id: int
    qty: int = 1


class OrderIn(BaseModel):
    items: List[OrderItemIn]


# ------------------------------------------------------------------ #
# Auth
# ------------------------------------------------------------------ #
@app.post("/api/auth/register")
async def register(
    username: str = Form(...),
    password: str = Form(...),
    files: List[UploadFile] = File(...),
):
    """Registro web: crea el usuario con contraseña + huella facial (varias fotos)."""
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    if existing:
        conn.close()
        raise HTTPException(status_code=400, detail="Ese nombre de usuario ya existe")

    images_bytes = [await f.read() for f in files]
    try:
        fingerprint = average_fingerprint(images_bytes)
    except Exception:
        conn.close()
        raise HTTPException(
            status_code=400, detail="No se pudieron procesar las imágenes"
        )

    pw_hash, salt = hash_password(password)
    cur = conn.execute(
        "INSERT INTO users (username, password_hash, password_salt, face_hash, granos) "
        "VALUES (?, ?, ?, ?, 0)",
        (username, pw_hash, salt, fingerprint),
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()

    token = create_session(user_id)
    return {"message": "Usuario registrado correctamente", "token": token, "username": username}


@app.post("/upload-dataset/")
async def upload_dataset(user_name: str = Form(...), files: List[UploadFile] = File(...)):
    """
    Compatibilidad con la app móvil (Expo) ya existente en el repo:
    mismo path ('/upload-dataset/') y mismos nombres de campo
    ('user_name', 'files') que ya espera components/OpenCamera.tsx, así
    la app móvil puede seguir usándose sin tocarla.

    Crea o actualiza la huella facial de un usuario a partir de varias fotos.
    """
    images_bytes = [await f.read() for f in files]
    try:
        fingerprint = average_fingerprint(images_bytes)
    except Exception:
        raise HTTPException(
            status_code=400, detail="No se pudieron procesar las imágenes"
        )

    conn = get_db()
    user = conn.execute(
        "SELECT id FROM users WHERE username = ?", (user_name,)
    ).fetchone()
    if user:
        conn.execute("UPDATE users SET face_hash = ? WHERE id = ?", (fingerprint, user["id"]))
    else:
        conn.execute(
            "INSERT INTO users (username, face_hash, granos) VALUES (?, ?, 0)",
            (user_name, fingerprint),
        )
    conn.commit()
    conn.close()
    return {"message": f"Dataset facial de '{user_name}' actualizado con {len(images_bytes)} imágenes"}


@app.post("/api/auth/login-face")
async def login_face(files: List[UploadFile] = File(...)):
    images_bytes = [await f.read() for f in files]
    try:
        probe = average_fingerprint(images_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="No se pudo procesar la imagen")

    conn = get_db()
    users = conn.execute("SELECT * FROM users WHERE face_hash IS NOT NULL").fetchall()

    best = None
    best_dist = None
    for u in users:
        dist = hamming_distance(probe, u["face_hash"])
        if best_dist is None or dist < best_dist:
            best_dist, best = dist, u

    if best is None or best_dist > MATCH_THRESHOLD:
        conn.close()
        raise HTTPException(status_code=401, detail="Rostro no reconocido")

    token = create_session(best["id"])
    conn.close()
    return {"token": token, "username": best["username"]}


@app.post("/api/auth/login-password")
def login_password(data: LoginPasswordIn):
    conn = get_db()
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (data.username,)
    ).fetchone()
    if (
        not user
        or not user["password_hash"]
        or not verify_password(data.password, user["password_salt"], user["password_hash"])
    ):
        conn.close()
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

    token = create_session(user["id"])
    conn.close()
    return {"token": token, "username": user["username"]}


@app.post("/api/auth/logout")
def logout(user: dict = Depends(get_current_user)):
    return {"message": "Sesión cerrada"}


# ------------------------------------------------------------------ #
# Menú
# ------------------------------------------------------------------ #
@app.get("/api/menu")
def get_menu(category: Optional[str] = None):
    conn = get_db()
    if category:
        rows = conn.execute(
            "SELECT * FROM menu_items WHERE category = ? ORDER BY featured DESC, id",
            (category,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM menu_items ORDER BY featured DESC, id"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ------------------------------------------------------------------ #
# Pedidos
# ------------------------------------------------------------------ #
@app.post("/api/orders")
def create_order(order: OrderIn, user: dict = Depends(get_current_user)):
    if not order.items:
        raise HTTPException(status_code=400, detail="El pedido está vacío")

    conn = get_db()
    total = 0.0
    resolved = []
    for item in order.items:
        row = conn.execute(
            "SELECT * FROM menu_items WHERE id = ?", (item.menu_item_id,)
        ).fetchone()
        if not row:
            conn.close()
            raise HTTPException(
                status_code=404, detail=f"Producto {item.menu_item_id} no existe"
            )
        total += row["price"] * item.qty
        resolved.append((row["id"], row["name"], row["price"], item.qty))

    cur = conn.execute(
        "INSERT INTO orders (user_id, total) VALUES (?, ?)", (user["id"], total)
    )
    order_id = cur.lastrowid
    for menu_item_id, name, price, qty in resolved:
        conn.execute(
            "INSERT INTO order_items (order_id, menu_item_id, name, price, qty) "
            "VALUES (?, ?, ?, ?, ?)",
            (order_id, menu_item_id, name, price, qty),
        )

    # "Granos" = puntos de lealtad, se ven en la pantalla de Perfil
    granos_earned = max(1, int(total))
    conn.execute(
        "UPDATE users SET granos = granos + ? WHERE id = ?", (granos_earned, user["id"])
    )
    conn.commit()
    conn.close()
    return {"order_id": order_id, "total": round(total, 2), "granos_earned": granos_earned}


@app.get("/api/orders")
def list_orders(user: dict = Depends(get_current_user)):
    conn = get_db()
    orders = conn.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user["id"],)
    ).fetchall()
    result = []
    for o in orders:
        items = conn.execute(
            "SELECT * FROM order_items WHERE order_id = ?", (o["id"],)
        ).fetchall()
        result.append(
            {
                "id": o["id"],
                "total": o["total"],
                "created_at": o["created_at"],
                "items": [dict(i) for i in items],
            }
        )
    conn.close()
    return result


# ------------------------------------------------------------------ #
# Perfil
# ------------------------------------------------------------------ #
@app.get("/api/profile")
def get_profile(user: dict = Depends(get_current_user)):
    return {
        "username": user["username"],
        "granos": user["granos"],
        "avatar_url": user["avatar_url"],
    }


@app.put("/api/profile")
def update_profile(data: ProfileUpdateIn, user: dict = Depends(get_current_user)):
    conn = get_db()
    if data.avatar_url is not None:
        conn.execute(
            "UPDATE users SET avatar_url = ? WHERE id = ?", (data.avatar_url, user["id"])
        )
        conn.commit()
    conn.close()
    return {"message": "Perfil actualizado"}


# ------------------------------------------------------------------ #
# Frontend estático
# ------------------------------------------------------------------ #
app.mount("/app", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


@app.get("/")
def root():
    return RedirectResponse(url="/app/login.html")
