import sqlite3, json, time, pathlib
DB = pathlib.Path(__file__).resolve().parents[1] / "alone.db"
def conn():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c
def init():
    with conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, topic TEXT, summary TEXT, created REAL, material_hash TEXT);
        CREATE TABLE IF NOT EXISTS recall(id INTEGER PRIMARY KEY, sid INTEGER, pid TEXT, prompt TEXT, expected TEXT, answer TEXT, score INTEGER, verdict TEXT, ts REAL);
        CREATE TABLE IF NOT EXISTS mcq_log(id INTEGER PRIMARY KEY, sid INTEGER, mid TEXT, chosen INTEGER, correct INTEGER, ts REAL);
        CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, sid INTEGER, day_offset INTEGER, kind TEXT, focus TEXT, due REAL, done INTEGER DEFAULT 0);
        """)
def save_session(topic, summary, mh):
    with conn() as c:
        cur=c.execute("INSERT INTO sessions(topic,summary,created,material_hash) VALUES(?,?,?,?)",(topic,summary,time.time(),mh))
        return cur.lastrowid
def log_recall(sid,pid,prompt,expected,answer,score,verdict):
    with conn() as c:
        c.execute("INSERT INTO recall(sid,pid,prompt,expected,answer,score,verdict,ts) VALUES(?,?,?,?,?,?,?,?)",
                  (sid,pid,prompt,json.dumps(expected),answer,score,verdict,time.time()))
def log_mcq(sid,mid,chosen,correct):
    with conn() as c:
        c.execute("INSERT INTO mcq_log(sid,mid,chosen,correct,ts) VALUES(?,?,?,?,?)",(sid,mid,chosen,int(correct),time.time()))
def save_reviews(sid, reviews):
    with conn() as c:
        for r in reviews:
            c.execute("INSERT INTO reviews(sid,day_offset,kind,focus,due) VALUES(?,?,?,?,?)",
                      (sid,r.get("day_offset"),r.get("kind"),r.get("focus"),time.time()+r.get("day_offset",0)*86400))
def due_reviews():
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT r.*, s.topic FROM reviews r JOIN sessions s ON s.id=r.sid WHERE r.done=0 AND r.due<=? ORDER BY r.due",(time.time(),))]
def stats(sid=None):
    with conn() as c:
        q="SELECT AVG(score) a, COUNT(*) n FROM recall" + (" WHERE sid=?" if sid else "")
        rec=c.execute(q,(sid,) if sid else ()).fetchone()
        q2="SELECT COUNT(*) tot, SUM(correct) ok FROM mcq_log" + (" WHERE sid=?" if sid else "")
        m=c.execute(q2,(sid,) if sid else ()).fetchone()
        return {"recall_avg": round(rec["a"] or 0), "recall_n": rec["n"], "mcq_total": m["tot"] or 0, "mcq_correct": m["ok"] or 0}
