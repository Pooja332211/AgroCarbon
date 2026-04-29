from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from db import get_connection, init_db

app = FastAPI()

# allow frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()

# ----------------------

class Register(BaseModel):
    username: str
    email: str
    password: str

class Login(BaseModel):
    username: str
    password: str

# ----------------------

@app.post("/auth/register")
def register(data: Register):
    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("INSERT INTO users (username,email,password) VALUES (?,?,?)",
                    (data.username, data.email, data.password))
        conn.commit()
        return {"message": "registered"}
    except:
        raise HTTPException(400, "User exists")
    finally:
        conn.close()

# ----------------------

@app.post("/auth/login")
def login(data: Login):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                (data.username, data.password))

    user = cur.fetchone()
    conn.close()

    if not user:
        raise HTTPException(401, "Invalid login")

    return {"username": user["username"]}