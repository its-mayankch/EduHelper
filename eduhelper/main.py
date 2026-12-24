"""FastAPI application and session-scoped student API."""
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from . import db, demo, curriculum, llm, learning, rag

@asynccontextmanager
async def lifespan(app):
    db.init()
    yield

app=FastAPI(title="EduHelper",version="1.0.0",lifespan=lifespan)

@app.middleware("http")
async def session(request: Request, call_next):
    if not request.url.path.startswith("/api/"):
        return await call_next(request)
    # Reject cross-origin browser writes (no CORS is enabled).
    origin=request.headers.get("origin")
    if request.method not in {"GET","HEAD","OPTIONS"} and origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
        return JSONResponse({"detail":"Cross-origin writes are not permitted."},status_code=403)
    sid=request.cookies.get("eduhelper_session","")
    if not re.fullmatch(r"[0-9a-f]{32}",sid):
        sid=db.uid()
    with db.connection() as con:
        con.execute("INSERT OR IGNORE INTO students(id) VALUES(?)",(sid,))
    request.state.student=sid
    res=await call_next(request)
    if request.cookies.get("eduhelper_session")!=sid:
        res.set_cookie("eduhelper_session",sid,httponly=True,samesite="strict",max_age=60*60*24*180,
                       secure=os.getenv("COOKIE_SECURE","false").lower()=="true")
    return res

@app.exception_handler(llm.AIError)
async def ai_error(request, exc):
    return JSONResponse({"detail":str(exc)},status_code=503)

@app.exception_handler(ValueError)
async def value_error(request, exc):
    return JSONResponse({"detail":str(exc)},status_code=400)

def owner(request):
    return request.state.student

def subject_for(request,sid):
    with db.connection() as con:
        row=con.execute("SELECT * FROM subjects WHERE id=? AND student_id=?",(sid,owner(request))).fetchone()
    if not row:
        raise HTTPException(404,"Subject not found.")
    return dict(row)

def check_doc(request, sid, docid):
    if docid:
        with db.connection() as con:
            ok=con.execute("SELECT 1 FROM documents WHERE id=? AND subject_id=? AND student_id=?",(docid,sid,owner(request))).fetchone()
        if not ok:
            raise HTTPException(404,"Document not found.")

class SubjectIn(BaseModel):
    name:str=Field(min_length=2,max_length=160)

class QuizIn(BaseModel):
    count:Literal[5,10,15,20]=20
    focus:str=Field(default="",max_length=400)
    document_id:str|None=None
    kind:Literal["diagnostic","practice","revision"]="diagnostic"

class AnswersIn(BaseModel):
    answers:list[int]=Field(min_length=1,max_length=20)

class RoadmapIn(BaseModel):
    focus:str=Field(default="",max_length=400)

class TopicIn(BaseModel):
    title:str=Field(min_length=1,max_length=150)
    description:str=Field(min_length=1,max_length=600)

class RoadmapSave(BaseModel):
    topics:list[TopicIn]=Field(min_length=1,max_length=15)

class ProgressIn(BaseModel):
    completed:bool

class DocumentTask(BaseModel):
    document_id:str
    task:Literal["notes","questions","answer"]
    focus:str=Field(default="",max_length=1000)

class TutorIn(BaseModel):
    message:str=Field(min_length=2,max_length=2000)
    document_id:str|None=None

@app.get("/api/config")
def config():
    return {"llm":llm.configured(),"search":bool(os.getenv("TAVILY_API_KEY","").strip()),
            "embeddings":bool(os.getenv("EMBEDDING_MODEL","").strip() and llm.configured()),"demo_subject":demo.TOPIC,
            "builtin_subjects":curriculum.subjects()}

@app.get("/api/subjects")
def subjects(request:Request):
    with db.connection() as con:
        rows=con.execute("""SELECT s.*, COUNT(t.id) AS total,
            COALESCE(SUM(t.completed),0) AS completed FROM subjects s
            LEFT JOIN topics t ON s.id=t.subject_id WHERE s.student_id=?
            GROUP BY s.id ORDER BY s.created_at DESC""",(owner(request),))
        return [{**dict(r),"builtin_course":curriculum.subject_key(r["name"])} for r in rows]

@app.post("/api/subjects",status_code=201)
def create_subject(body:SubjectIn,request:Request):
    name=body.name.strip()
    if len(name)<2:
        raise ValueError("Enter a subject name.")
    sid=db.uid()
    with db.connection() as con:
        con.execute("INSERT INTO subjects(id,student_id,name) VALUES(?,?,?)",(sid,owner(request),name))
        # A built-in subject is an explicit choice of a prepared curriculum.
        for pos,(title,description,_,_) in enumerate(curriculum.chapters(name)):
            con.execute("INSERT INTO topics(id,subject_id,title,description,position) VALUES(?,?,?,?,?)",
                        (db.uid(),sid,title,description,pos))
    return subject_for(request,sid)

@app.get("/api/subjects/{sid}")
def detail(sid:str,request:Request):
    s=subject_for(request,sid)
    s["builtin_chapters"]=[t for t,_,_,_ in curriculum.chapters(s["name"])]
    s["builtin_plan"]=[{"title":t,"description":d} for t,d,_,_ in curriculum.chapters(s["name"])]
    with db.connection() as con:
        s["topics"]=[dict(r) for r in con.execute("SELECT * FROM topics WHERE subject_id=? ORDER BY position",(sid,))]
        s["documents"]=[dict(r) for r in con.execute("SELECT id,name,pages,created_at FROM documents WHERE subject_id=? AND student_id=? ORDER BY created_at DESC",(sid,owner(request)))]
        s["attempts"]=[{**dict(r),"breakdown":db.loads(r["breakdown"])} for r in con.execute("SELECT id,score,breakdown,created_at FROM attempts WHERE subject_id=? AND student_id=? ORDER BY created_at,id",(sid,owner(request)))]
        s["messages"]=[dict(r) for r in con.execute("SELECT role,content FROM messages WHERE subject_id=? AND student_id=? ORDER BY id DESC LIMIT 30",(sid,owner(request)))][::-1]
    return s

@app.get("/api/subjects/{sid}/lesson")
def builtin_lesson(sid:str,request:Request,topic:str):
    s=subject_for(request,sid)
    chapter=next((c for c in curriculum.chapters(s["name"]) if c[0].casefold()==topic.strip().casefold()),None)
    if not chapter:
        raise HTTPException(404,"No built-in lesson for this chapter.")
    return {"title":chapter[0],"description":chapter[1],"body":chapter[2],"mode":"curated"}

@app.post("/api/subjects/{sid}/documents")
async def upload(sid:str,request:Request,file:UploadFile=File(...)):
    subject_for(request,sid)
    content=await file.read(rag.MAX_BYTES+1)
    try:
        return await run_in_threadpool(rag.store_document,owner(request),sid,file.filename or "notes.txt",content)
    except (RuntimeError,UnicodeDecodeError) as ex:
        raise HTTPException(400,"This file could not be parsed as readable text.") from ex
    finally:
        await file.close()

@app.post("/api/subjects/{sid}/documents/action")
def doc_action(sid:str,body:DocumentTask,request:Request):
    s=subject_for(request,sid)
    check_doc(request,sid,body.document_id)
    return learning.document_output(owner(request),s,body.document_id,body.task,body.focus.strip())

@app.post("/api/subjects/{sid}/quizzes")
def quiz(sid:str,body:QuizIn,request:Request):
    s=subject_for(request,sid)
    check_doc(request,sid,body.document_id)
    return learning.make_quiz(owner(request),s,body.count,body.focus,body.document_id,body.kind)

@app.post("/api/subjects/{sid}/quizzes/{qid}/submit")
def submit(sid:str,qid:str,body:AnswersIn,request:Request):
    s=subject_for(request,sid)
    with db.connection() as con:
        q=con.execute("SELECT questions,kind FROM quizzes WHERE id=? AND student_id=? AND subject_id=?",(qid,owner(request),sid)).fetchone()
        if not q:
            raise HTTPException(404,"Quiz not found.")
        if con.execute("SELECT 1 FROM attempts WHERE quiz_id=? AND student_id=?",(qid,owner(request))).fetchone():
            raise HTTPException(409,"Quiz already submitted. Generate another assessment.")
        result=learning.evaluate(db.loads(q["questions"]),body.answers)
        con.execute("INSERT INTO attempts(id,student_id,subject_id,quiz_id,score,answers,breakdown) VALUES(?,?,?,?,?,?,?)",
                    (db.uid(),owner(request),sid,qid,result["score"],db.dumps(body.answers),db.dumps(result["breakdown"])))
        if q["kind"]=="diagnostic":
            con.execute("UPDATE subjects SET level=? WHERE id=?",(result["level"],sid))
        for b in result["breakdown"]:
            con.execute("UPDATE topics SET mastery=?, updated_at=CURRENT_TIMESTAMP WHERE subject_id=? AND lower(title)=lower(?)",(b["percent"],sid,b["topic"]))
    return result

@app.post("/api/subjects/{sid}/roadmap/preview")
def preview(sid:str,body:RoadmapIn,request:Request):
    s=subject_for(request,sid)
    with db.connection() as con:
        last=con.execute("SELECT breakdown FROM attempts WHERE subject_id=? AND student_id=? ORDER BY rowid DESC LIMIT 1",(sid,owner(request))).fetchone()
    return {"topics":learning.roadmap(s,db.loads(last["breakdown"]) if last else [],body.focus)}

@app.put("/api/subjects/{sid}/roadmap")
def save_roadmap(sid:str,body:RoadmapSave,request:Request):
    subject_for(request,sid)
    titles=[t.title.strip().casefold() for t in body.topics]
    if len(titles)!=len(set(titles)) or not all(titles):
        raise ValueError("Roadmap topics must be distinct and nonempty.")
    with db.connection() as con:
        existing={r["title"].casefold():dict(r) for r in con.execute("SELECT * FROM topics WHERE subject_id=?",(sid,))}
        last=con.execute("SELECT breakdown FROM attempts WHERE subject_id=? ORDER BY rowid DESC LIMIT 1",(sid,)).fetchone()
        mastery={x["topic"].casefold():x["percent"] for x in db.loads(last["breakdown"])} if last else {}
        con.execute("DELETE FROM topics WHERE subject_id=?",(sid,))
        for pos,t in enumerate(body.topics):
            old=existing.get(t.title.strip().casefold(),{})
            con.execute("INSERT INTO topics(id,subject_id,title,description,position,completed,mastery) VALUES(?,?,?,?,?,?,?)",
                (old.get("id",db.uid()),sid,t.title.strip(),t.description.strip(),pos,old.get("completed",0),old.get("mastery",mastery.get(t.title.strip().casefold()))))
    return {"saved":True}

@app.patch("/api/subjects/{sid}/topics/{tid}")
def progress(sid:str,tid:str,body:ProgressIn,request:Request):
    subject_for(request,sid)
    with db.connection() as con:
        cur=con.execute("UPDATE topics SET completed=?,updated_at=CURRENT_TIMESTAMP WHERE id=? AND subject_id=?",(int(body.completed),tid,sid))
        if not cur.rowcount:
            raise HTTPException(404,"Topic not found.")
        return dict(con.execute("SELECT * FROM topics WHERE id=?",(tid,)).fetchone())

@app.get("/api/subjects/{sid}/resources")
def get_resources(sid:str,request:Request,focus:str=""):
    s=subject_for(request,sid)
    query=f"{s['name']} {focus[:250]} {s['level']} tutorial learning websites YouTube lectures interactive tools"
    return learning.resources(query,s)

@app.post("/api/subjects/{sid}/tutor")
def chat(sid:str,body:TutorIn,request:Request):
    s=subject_for(request,sid)
    check_doc(request,sid,body.document_id)
    return learning.tutor(owner(request),s,body.message,body.document_id)

app.mount("/",StaticFiles(directory=Path(__file__).parent/"static",html=True),name="ui")
