from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.document_processor import process_document, extract_clauses_from_pdf
from app.vector_store import build_faiss_index, semantic_search
from app.llm_interface import ask_llm

router = APIRouter()

@router.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    file_name = file.filename
    return process_document(file_name, content)

@router.post("/query-pdf")
async def query_pdf(file: UploadFile = File(...), query: str = Form(...)):
    try:
        contents = await file.read()
        clauses = extract_clauses_from_pdf(contents)

        if not clauses:
            raise HTTPException(status_code=400, detail="No clauses found in document")

        index, _ = build_faiss_index(clauses)
        top_clauses = semantic_search(query, index, clauses)

        # Send clauses + query to Gemini
        context = "\n".join(top_clauses)
        llm_answer = ask_llm(query, context)

        return {
            "query": query,
            "matched_clauses": top_clauses,
            "llm_answer": llm_answer
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))