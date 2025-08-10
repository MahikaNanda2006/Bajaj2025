from pathlib import Path
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from io import BytesIO
from PyPDF2 import PdfReader
from app.routes import router
import traceback

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Get base directory relative to this file
BASE_DIR = Path(__file__).parent.resolve()

# Mount static files folder, using absolute path
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

app.include_router(router)

@app.post("/extract")
async def extract_info(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        reader = PdfReader(BytesIO(contents))
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"

        return {"text": text[:1000]}  # Return only first 1000 chars to test

    except Exception as e:
        print("❌ Error during file processing:")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/")
async def serve_frontend():
    # Serve index.html using absolute path
    return FileResponse(BASE_DIR / "static" / "index.html")
