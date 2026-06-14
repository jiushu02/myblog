import sqlite3, os, hashlib
from datetime import date
DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
def init_db():
    conn = get_db()
    conn.execute("CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY AUTOINCREMENT, tag TEXT NOT NULL DEFAULT '技术', title TEXT NOT NULL, summary TEXT NOT NULL, body TEXT DEFAULT '', date TEXT NOT NULL, read_time TEXT DEFAULT '1 分钟')")
    conn.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    cnt = conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
    if cnt == 0:
        defaults = [
            ("技术", "如何搭建一个个人博客", "从零开始搭建属于你自己的个人博客网站，包括域名、部署、主题配置等完整流程。", "", str(date.today()), "5 分钟"),
            ("旅行", "云南大理 · 一周漫游记", "苍山洱海，古城小巷。记录在大理的一周慢生活，一些值得推荐的角落和美食。", "", "2026-05-28", "8 分钟"),
            ("摄影", "街头摄影入门：捕捉日常中的光影", "分享一些街头摄影的心得和技巧，如何用普通相机拍出有故事感的照片。", "", "2026-04-15", "6 分钟"),
            ("阅读", "2026 上半年书单推荐", "上半年读过的 12 本书，精选 5 本最值得推荐的分享给你。", "", "2026-03-20", "4 分钟"),
            ("生活", "30 岁之后，我学会的几件事", "一些关于成长、工作和人际关系的思考。", "", "2026-02-10", "7 分钟"),
        ]
        for t, ti, su, bo, da, rt in defaults:
            conn.execute("INSERT INTO posts (tag,title,summary,body,date,read_time) VALUES (?,?,?,?,?,?)", (t, ti, su, bo, da, rt))
    pwd = conn.execute("SELECT value FROM settings WHERE key='password'").fetchone()
    if not pwd:
        h = hashlib.sha256("admin123".encode()).hexdigest()
        conn.execute("INSERT INTO settings (key,value) VALUES ('password',?)", (h,))
    conn.commit()
    conn.close()
