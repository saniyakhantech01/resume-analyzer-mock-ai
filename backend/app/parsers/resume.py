import logging
import os
import re
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.schemas.models import Resume
from app.services.extract import skills


def parser_roots(ext: str) -> list[str]:
    # An isolated interpreter cannot see packages added by a serverless launcher.
    # Pass only parser installation directories, never the full environment.
    packages = ("pymupdf",) if ext == ".pdf" else ("docx", "lxml", "typing_extensions")
    roots = set()
    for package in packages:
        spec = find_spec(package)
        if not spec or not spec.origin:
            raise HTTPException(503, "Document parser unavailable. Please retry later.")
        path = Path(spec.origin).absolute()
        roots.add(
            str(path.parent.parent if spec.submodule_search_locations else path.parent)
        )
    return sorted(roots)


def parse(file: UploadFile):
    ext = Path((file.filename or "").replace("\\", "/")).suffix.lower()
    data = file.file.read(5242881)
    if len(data) > 5242880:
        raise HTTPException(413, "Maximum upload is 5 MB.")
    if ext not in (".pdf", ".docx") or not data.startswith(
        b"%PDF-" if ext == ".pdf" else b"PK\x03\x04"
    ):
        raise HTTPException(415, "Choose a valid PDF or DOCX.")
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-I",
                "-S",
                str(Path(__file__).resolve().with_name("worker.py")),
                ext,
                *parser_roots(ext),
            ],
            input=data,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=9,
            check=False,
            env={k: os.environ[k] for k in ("LD_LIBRARY_PATH",) if k in os.environ},
        )
    except subprocess.TimeoutExpired:
        raise HTTPException(422, "Document processing timed out.")
    except OSError as exc:
        logging.getLogger("uvicorn.error").error(
            "parser_start_failed errno=%s", exc.errno
        )
        raise HTTPException(
            503, "Document parser unavailable. Please retry later."
        ) from exc
    if result.returncode not in (0, 20, 21):
        logging.getLogger("uvicorn.error").error(
            "parser_worker_failed exit=%s", result.returncode
        )
        raise HTTPException(503, "Document parser unavailable. Please retry later.")
    if result.returncode:
        raise HTTPException(
            422,
            "Unreadable, encrypted or too complex. Use up to 25 PDF pages and 60,000 characters.",
        )
    text = result.stdout.decode().strip()
    if not text:
        raise HTTPException(
            422,
            "Empty or scanned document. OCR is unsupported. Upload selectable text.",
        )
    sections = {}
    key = "intro"
    for line in text.splitlines():
        m = re.match(
            r"^(?:(?:professional|work|technical|relevant|career|personal) )?(summary|profile|experience|employment history|skills|education|projects|certifications|achievements)(?:$|:\s*)",
            line.strip(),
            re.IGNORECASE,
        )
        if m:
            key = m[1].lower()
            key = {"profile": "summary", "employment history": "experience"}.get(
                key, key
            )
            line = line.strip()[m.end() :]
        if line.strip():
            sections[key] = (sections.get(key, "") + "\n" + line.strip()).strip()
    first = sections.get("intro", "").split("\n")[0]
    name = (
        first
        if re.fullmatch(r"[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}", first)
        and not skills(first)
        and not re.search("Developer|Engineer|Resume|Analyst", first)
        else None
    )
    return Resume(text=text, name=name, sections=sections, skills=skills(text))
