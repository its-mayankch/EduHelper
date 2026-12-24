"""Page-preserving PDF ingestion and configurable vector retrieval."""
import io
import re
from pathlib import Path
import fitz
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from . import db, llm

MAX_BYTES = 12 * 1024 * 1024
MAX_PAGES = 150

def ingest(name, content):
    if len(content) > MAX_BYTES:
        raise ValueError("File is too large (12 MB maximum).")
    suffix = Path(name).suffix.lower()
    if suffix == ".pdf":
        with fitz.open(stream=content, filetype="pdf") as pdf:
            if pdf.needs_pass:
                raise ValueError("Encrypted PDFs are not supported.")
            if len(pdf) > MAX_PAGES:
                raise ValueError("PDF is too long (150 pages maximum).")
            pages = [(i+1, p.get_text()) for i, p in enumerate(pdf)]
    elif suffix in {".txt",".md"}:
        pages = [(1, content.decode("utf-8"))]
    else:
        raise ValueError("Upload a PDF, TXT or Markdown file.")
    chunks = []
    for page, body in pages:
        words = re.sub(r"\s+", " ", body).strip().split()
        for start in range(0, len(words), 180):
            snippet = " ".join(words[start:start+220])
            if snippet:
                chunks.append({"page":page, "content":snippet})
            if start + 220 >= len(words):
                break
    if not chunks:
        raise ValueError("No readable text found. Scanned images need OCR before upload.")
    if len(chunks) > 1400:
        raise ValueError("Document has too much extracted text. Split it into smaller files.")
    return len(pages), chunks

def store_document(student, subject, name, content):
    pages, chunks = ingest(name, content)
    vectors = []
    if llm.configured():
        for i in range(0, len(chunks), 32):
            batch = llm.embeddings([c["content"] for c in chunks[i:i+32]])
            if batch is None:
                break
            vectors.extend(batch)
    if vectors and len(vectors) != len(chunks):
        raise llm.AIError("Embedding count did not match document chunks.")
    docid = db.uid()
    with db.connection() as con:
        con.execute("INSERT INTO documents(id,student_id,subject_id,name,pages) VALUES(?,?,?,?,?)",
                    (docid,student,subject,Path(name).name,pages))
        con.executemany("INSERT INTO chunks(document_id,page,content,embedding) VALUES(?,?,?,?)",
            [(docid,c["page"],c["content"],db.dumps(vectors[i]) if vectors else None) for i,c in enumerate(chunks)])
    return {"id":docid,"name":Path(name).name,"pages":pages,"chunks":len(chunks)}

def retrieve(student, subject, query, docid=None, k=6):
    sql = """SELECT c.id,c.content,c.page,c.embedding,d.name,d.id AS document_id
             FROM chunks c JOIN documents d ON c.document_id=d.id
             WHERE d.student_id=? AND d.subject_id=?"""
    args = [student,subject]
    if docid:
        sql += " AND d.id=?"
        args.append(docid)
    with db.connection() as con:
        records = [dict(r) for r in con.execute(sql,args)]
    if not records:
        return []
    texts = [r["content"] for r in records]
    scores = np.zeros(len(records))
    # Local sparse lexical vectors work entirely offline.
    try:
        tfidf = TfidfVectorizer(ngram_range=(1,2), sublinear_tf=True, stop_words="english")
        matrix = tfidf.fit_transform(texts + [query])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    except ValueError:
        pass
    if all(r["embedding"] for r in records) and llm.configured():
        vec = llm.embeddings([query])
        if vec:
            try:
                dense = cosine_similarity(np.asarray(vec), np.asarray([db.loads(r["embedding"]) for r in records])).ravel()
                scores = 0.35*scores + 0.65*np.clip(dense,0,1)
            except ValueError:
                pass
    # Generic "summarize" requests need broad coverage, not irrelevant top matches.
    ordered = sorted(range(len(records)), key=lambda i:float(scores[i]), reverse=True)
    if max(scores, default=0) <= 0.001:
        return []
    result = []
    for i in ordered[:k]:
        if scores[i] <= 0.001:
            continue
        rec = {key:value for key,value in records[i].items() if key != "embedding"}
        rec["score"] = round(float(scores[i]),4)
        result.append(rec)
    return result

def overview(student, subject, docid=None, k=12):
    sql = """SELECT c.content,c.page,d.name,d.id AS document_id FROM chunks c
        JOIN documents d ON c.document_id=d.id WHERE d.student_id=? AND d.subject_id=?"""
    args = [student,subject]
    if docid:
        sql += " AND d.id=?"; args.append(docid)
    sql += " ORDER BY d.id,c.page,c.id"
    with db.connection() as con:
        rows = [dict(r) for r in con.execute(sql,args)]
    if len(rows)>k:
        rows = [rows[round(i*(len(rows)-1)/(k-1))] for i in range(k)]
    return rows

def context(rows):
    return "\n\n".join(f"[S{i+1}] {r['name']} (p. {r['page']})\n{r['content']}" for i,r in enumerate(rows))
