from fastapi import APIRouter, HTTPException, status
from database import get_db_connection
from models import LoginRequest

router = APIRouter(prefix="/api", tags=["Auth"])

@router.post("/login")
def login(data: LoginRequest):
    conn = get_db_connection()
    cursor = conn.cursor()

    # Mencari user berdasarkan username dan password yang diinput
    cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (data.username, data.password))
    user = cursor.fetchone()
    conn.close()

    if user:
        return {"status": "success", "message": "Login berhasil!", "username": user["username"]}
    else:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Username atau Password salah!"
        )