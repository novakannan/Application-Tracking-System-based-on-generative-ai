from fastapi import FastAPI, UploadFile, Form, Request
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os
from utils import parse_pdf, generate_pdf
from agents import tailor_resume

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/tailor")
async def tailor(resume: UploadFile, jd: str = Form(...)):
    resume_path = f"temp_{resume.filename}"
    with open(resume_path, "wb") as f:
        f.write(await resume.read())
    
    resume_text = parse_pdf(resume_path)
    tailored_text = tailor_resume(resume_text, jd)
    output_path = "tailored_resume.pdf"
    generate_pdf(tailored_text, output_path)
    
    os.remove(resume_path)  # Cleanup
    return FileResponse(output_path, media_type="application/pdf", filename="tailored_resume.pdf")