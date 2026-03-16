# src/api/main.py
import sys
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(os.path.dirname(__file__), "../query_gen"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../context"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../intent"))
sys.path.append(os.path.join(os.path.dirname(__file__), "../entity"))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pipeline import process_query

app = FastAPI(title="Text-to-SQL API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

class QueryRequest(BaseModel):
    question: str
    session_id: str = "default"

@app.post("/query")
def query_db(req: QueryRequest):
    result = process_query(req.question)
    return result

@app.get("/health")
def health():
    return {"status": "running", "message": "Text-to-SQL API is ready!"}

@app.get("/")
def root():
    return {"message": "Welcome to Text-to-SQL API!"}
