import os
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, Form, HTTPException, Response, UploadFile

from app.ai.coach import coach
from app.core.security import install
from app.parsers.resume import parse
from app.schemas.models import Analysis, Input, Job, Resume
from app.scoring.engine import score
from app.services.extract import job
from app.services.report import report

load_dotenv()
app = FastAPI(title="AI Resume Analyzer")


@app.get("/api/v1/health")
def health():
    return {"status": "ok", "live": os.getenv("LLM_PROVIDER") == "chat"}


app.post("/api/v1/resume/parse", response_model=Resume)(parse)
app.post("/api/v1/job-description/analyze", response_model=Job)(job)


@app.post("/api/v1/analyze")
def analyze(
    file: UploadFile,
    description: str = Form(min_length=10, max_length=12000, pattern=r"\w"),
    title: str = Form("", max_length=120),
    consent: bool = Form(False),
) -> Analysis:
    if len(description.strip()) < 10:
        raise HTTPException(422, "Enter at least ten characters.")
    r = parse(file)
    j = job(Input(description=description, title=title))
    s = score(r, j, description)
    return Analysis(analysisId=uuid4(), **coach(r, s, consent).model_dump(), **s)


@app.post(
    "/api/v1/report/generate",
    responses={200: {"content": {"application/pdf": {}}}},
    response_class=Response,
)
def generate(data: Analysis):
    if len(data.model_dump_json()) > 350000:
        raise HTTPException(413, "Report too large.")
    try:
        return Response(
            report(data),
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=analysis.pdf"},
        )
    except ValueError:
        raise HTTPException(422, "Report exceeds page limit.")


install(app)
