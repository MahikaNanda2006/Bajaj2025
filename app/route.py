from fastapi import APIRouter, UploadFile, File
from app.document_processor import process_document

router = APIRouter()

@router.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    content = await file.read()
    file_name = file.filename
    return process_document(file_name, content)
 
