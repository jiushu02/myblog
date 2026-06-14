import os, hashlib, datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import get_db, init_db

app = FastAPI(title="MyBlog API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

init_db()

class PostCreate(BaseModel):
    tag: str
    title: str
    summary: str
    body: str = ""

class LoginReq(BaseModel):
    password: str

@app.get("/api/posts")
def list_posts():
    db = get_db()
    rows = db.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
    db.close()
    return [dict(r) for r in rows]

@app.get("/api/posts/{pid}")
def get_post(pid: int):
    db = get_db()
    row = db.execute("SELECT * FROM posts WHERE id=?", (pid,)).fetchone()
    db.close()
    if not row:
        raise HTTPException(404, "文章不存在")
    return dict(row)

@app.post("/api/posts")
def create_post(p: PostCreate):
    now = str(datetime.date.today())
    rt = str(max(1, len(p.summary) // 50 + 1)) + " 分钟"
    db = get_db()
    cur = db.execute(
        "INSERT INTO posts (tag,title,summary,body,date,read_time) VALUES (?,?,?,?,?,?)",
        (p.tag, p.title, p.summary, p.body, now, rt),
    )
    db.commit()
    row = db.execute("SELECT * FROM posts WHERE id=?", (cur.lastrowid,)).fetchone()
    db.close()
    return dict(row)

@app.put("/api/posts/{pid}")
def update_post(pid: int, p: PostCreate):
    db = get_db()
    row = db.execute("SELECT * FROM posts WHERE id=?", (pid,)).fetchone()
    if not row:
        db.close()
        raise HTTPException(404, "文章不存在")
    rt = str(max(1, len(p.summary) // 50 + 1)) + " 分钟"
    db.execute(
        "UPDATE posts SET tag=?,title=?,summary=?,body=?,read_time=? WHERE id=?",
        (p.tag, p.title, p.summary, p.body, rt, pid),
    )
    db.commit()
    row = db.execute("SELECT * FROM posts WHERE id=?", (pid,)).fetchone()
    db.close()
    return dict(row)

@app.delete("/api/posts/{pid}")
def delete_post(pid: int):
    db = get_db()
    row = db.execute("SELECT * FROM posts WHERE id=?", (pid,)).fetchone()
    if not row:
        db.close()
        raise HTTPException(404, "文章不存在")
    db.execute("DELETE FROM posts WHERE id=?", (pid,))
    db.commit()
    db.close()
    return {"ok": True}

@app.post("/api/login")
def login(req: LoginReq):
    db = get_db()
    pwd = db.execute("SELECT value FROM settings WHERE key='password'").fetchone()
    db.close()
    if pwd and pwd["value"] == hashlib.sha256(req.password.encode()).hexdigest():
        return {"ok": True}
    raise HTTPException(401, "密码错误")

import os
os.makedirs("static", exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
