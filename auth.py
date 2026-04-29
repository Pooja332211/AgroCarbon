from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from db import get_connection

router = APIRouter(prefix="/auth", tags=["Authentication"])


# ── Pydantic request models ──────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


# ── Endpoints ────────────────────────────────────────────────────────────────

@router.post("/register")
def register(data: RegisterRequest):
    """Register a new user. Returns 400 on duplicate, never 500."""
    conn = get_connection()
    try:
        # Check duplicate username
        row = conn.execute(
            "SELECT id FROM users WHERE username = ?", (data.username,)
        ).fetchone()
        if row:
            raise HTTPException(status_code=400, detail="Username already taken")

        # Check duplicate email
        row = conn.execute(
            "SELECT id FROM users WHERE email = ?", (data.email,)
        ).fetchone()
        if row:
            raise HTTPException(status_code=400, detail="Email already registered")

        # Insert new user (plain-text password as requested; hash it later if needed)
        conn.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (data.username, data.email, data.password),
        )
        conn.commit()
        return {"message": "User registered successfully ✅", "username": data.username}

    except HTTPException:
        raise  # re-raise our own 400s cleanly
    except Exception as exc:
        # Catch-all so we NEVER return a raw 500
        raise HTTPException(status_code=400, detail=f"Registration failed: {exc}")
    finally:
        conn.close()


@router.post("/login")
def login(data: LoginRequest):
    """Login. Swagger shows username + password input fields automatically."""
    conn = get_connection()
    try:
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (data.username,)
        ).fetchone()

        if not user:
            raise HTTPException(status_code=401, detail="User not found")

        if user["password"] != data.password:
            raise HTTPException(status_code=401, detail="Incorrect password")

        return {
            "access_token": "demo-token",
            "token_type": "bearer",
            "username": user["username"],
            "email": user["email"],
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Login error: {exc}")
    finally:
        conn.close()