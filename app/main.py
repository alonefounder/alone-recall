from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from . import db, agent
import hashlib, json as J, pathlib, time
app = FastAPI(title="Alone Recall")
db.init()
CACHE = pathlib.Path(__file__).resolve().parents[1] / "cache"
CACHE.mkdir(exist_ok=True)

class Material(BaseModel):
    text: str

class Answer(BaseModel):
    sid: int
    pid: str
    answer: str

class Pick(BaseModel):
    sid: int

def _plan_for(sid):
    with db.conn() as c:
        srow = c.execute("SELECT material_hash FROM sessions WHERE id=?", (sid,)).fetchone()
    if not srow: raise HTTPException(404, "session not found")
    f = CACHE / f"{srow['material_hash']}.json"
    if not f.exists(): raise HTTPException(404, "plan cache missing")
    return J.loads(f.read_text())

@app.post("/api/plan")
def plan(m: Material):
    if not m.text.strip():
        raise HTTPException(400, "paste some study material first")
    data, meta = agent.make_plan(m.text)
    mh = hashlib.sha256(m.text.encode()).hexdigest()[:16]
    (CACHE / f"{mh}.json").write_text(J.dumps(data))
    sid = db.save_session(data.get("topic","Untitled"), data.get("summary",""), mh)
    return {"sid": sid, "plan": data, "model": meta}

@app.post("/api/grade")
def grade(a: Answer):
    with db.conn() as c:
        row = c.execute("SELECT prompt, expected FROM recall WHERE sid=? AND pid=? ORDER BY id DESC LIMIT 1", (a.sid, a.pid)).fetchone()
    if not row: raise HTTPException(404, "prompt not found")
    expected = J.loads(row["expected"]); prompt = row["prompt"]
    if len(a.answer.strip()) < 8:
        return {"verdict":"too short","score":0,"hit_points":[],"missed_points":expected,
                "hint":"Aim for 4-6 distinct points, not one line.","model_answer":""}
    g, meta = agent.grade_recall(prompt, expected, a.answer)
    db.log_recall(a.sid, a.pid, prompt, expected, a.answer, g.get("score",0), g.get("verdict",""))
    if g.get("score",0) < 80:
        try:
            h, _ = agent.hint_first(prompt, expected, a.answer)
            g.setdefault("hint", h.get("hint",""))
            g["missing_areas"] = h.get("missing_areas", g.get("missed_points",[]))
        except Exception: pass
    g["model"] = meta
    return g

@app.post("/api/next-mcq")
def next_mcq(p: Pick):
    plan = _plan_for(p.sid)
    asked = [r["mid"] for r in db.conn().execute("SELECT mid FROM mcq_log WHERE sid=?", (p.sid,))]
    wrongs = [r["mid"] for r in db.conn().execute("SELECT mid FROM mcq_log WHERE sid=? AND correct=0", (p.sid,))]
    pick, meta = agent.next_mcq(plan.get("mcqs",[]), asked, wrongs)
    pid = pick.get("pick_id")
    mcq = next((m for m in plan.get("mcqs",[]) if m["id"]==pid), None)
    if not mcq:
        remaining = [m for m in plan.get("mcqs",[]) if m["id"] not in asked]
        if not remaining: return {"done": True}
        mcq = remaining[0]; pick = {"pick_id": mcq["id"], "why": "next in bank"}
    return {"mcq": mcq, "why": pick.get("why",""), "model": meta}

@app.post("/api/answer-mcq")
def answer_mcq(sid:int, mid:str, chosen:int):
    plan = _plan_for(sid)
    mcq = next((m for m in plan.get("mcqs",[]) if m["id"]==mid), None)
    if not mcq: raise HTTPException(404, "mcq not found")
    correct = chosen == mcq["answer_index"]
    db.log_mcq(sid, mid, chosen, correct)
    return {"correct": correct, "answer_index": mcq["answer_index"], "explanation": mcq["explanation"]}

@app.get("/api/reviews")
def reviews():
    return {"due": db.due_reviews(), "stats": db.stats()}

@app.post("/api/done")
def done(sid:int):
    plan = _plan_for(sid)
    weak = [r["prompt"] for r in db.conn().execute("SELECT prompt FROM recall WHERE sid=? AND score<70", (sid,))]
    rev, meta = agent.schedule_review(plan.get("topic",""), weak[:4])
    db.save_reviews(sid, rev.get("reviews",[]))
    return {"reviews": rev.get("reviews",[]), "stats": db.stats(sid)}

@app.get("/")
def home():
    return FileResponse("static/index.html")

app.mount("/", StaticFiles(directory="static", html=True), name="static")

@app.get("/api/sample")
def sample():
    p = pathlib.Path(__file__).resolve().parents[1] / "seed" / "photosynthesis.md"
    return {"text": p.read_text()[:6000]}
