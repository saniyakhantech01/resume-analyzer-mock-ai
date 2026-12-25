import os
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.schemas.models import Breakdown, Evidence
from app.services.extract import patterns, professional, tokens, years


def coverage(items, found):
    return 100 * len(set(items) & set(found)) / len(items) if items else None


def similarity(a, b):
    if not a or not b:
        return None
    vectors = TfidfVectorizer(analyzer=lambda x: x).fit_transform([a, b])
    return float(np.clip(cosine_similarity(vectors[0], vectors[1])[0, 0] * 100, 0, 100))


def score(resume, j, text):
    clean = professional(resume.text)
    lines = [line for line in clean.splitlines() if line != resume.name]
    experience = professional(resume.sections.get("experience", "")).splitlines()
    lines = list(dict.fromkeys(experience + lines))
    matched = []
    uncertain = []
    proof = []
    for skill in j.required + j.preferred + j.other:
        hits = [line for line in lines if patterns[skill].search(line)]
        valid = [
            line
            for line in hits
            if not re.search(
                r"\b(no|never|without|learning|not|beginner|studying)\b",
                re.sub("machine learning", "ML", line, flags=re.IGNORECASE),
                re.IGNORECASE,
            )
        ]
        if valid:
            matched.append(skill)
            if valid[0][:220] not in proof:
                proof.append(valid[0][:220])
        elif hits or skill in j.other:
            uncertain.append(skill)

    def missing(group):
        return [s for s in group if s not in matched + uncertain]

    a = tokens(" ".join(lines))
    b = tokens(professional(text))
    seen = [k for k in j.keywords if k in set(a)]
    duration = years(
        professional(
            resume.sections.get("summary", "")
            + "\n"
            + resume.sections.get("experience", "")
            + "\n"
            + resume.sections.get("intro", "")
        )
    )
    alignment = (
        min(100, 100 * duration / j.years) if j.years and duration is not None else None
    )
    values = Breakdown(
        requiredSkills=coverage(j.required, matched),
        preferredSkills=coverage(j.preferred, matched),
        keywordCoverage=coverage(j.keywords, seen),
        experienceAlignment=alignment,
        textSimilarity=similarity(a, b),
    )
    raw = np.array(
        [float(v) for v in os.getenv("WEIGHTS", "45,10,15,20,10").split(",")]
    )
    if raw.shape != (5,) or not np.all(np.isfinite(raw) & (raw > 0)):
        raise ValueError("Invalid weights")
    active = raw * np.array([v is not None for k, v in values])
    weights = active / max(active.sum(), 1e-12)
    details = [
        "Supported: "
        + (", ".join(sorted(set(group) & set(matched))) or "none")
        + " / requested: "
        + (", ".join(group) or "none")
        for group in (j.required, j.preferred)
    ]
    details += [
        "Found: "
        + (", ".join(seen) or "none")
        + ". Unseen: "
        + (", ".join(k for k in j.keywords if k not in seen) or "none"),
        f"Explicit years · resume {duration if duration is not None else 'unknown'}, job {j.years or 'unspecified'}",
        "TF-IDF cosine over normalized terms. Shared terms: "
        + (", ".join(sorted(set(a) & set(b))[:15]) or "none"),
    ]
    evidence = [
        Evidence(category=k, weight=round(w * 100, 2), detail=d)
        for (k, v), w, d in zip(values, weights, details)
    ]
    warnings = [
        "Missing terms indicate missing evidence only. This estimate is not an employer or ATS score."
    ]
    if not active.any():
        warnings.append("No comparable evidence. Zero is a placeholder.")
    elif not active.all():
        warnings.append(
            "N/A categories have no comparable data. Their weights were redistributed proportionally."
        )
    checks = [
        {"label": label, "passed": ok}
        for label, ok in [
            ("Recognizable experience heading", "experience" in resume.sections),
            ("Separate skills section", "skills" in resume.sections),
            ("Education heading", "education" in resume.sections),
            ("Readable bullet markers", bool(re.search(r"(?m)^\s*[-•*]", resume.text))),
            ("No replacement characters", "�" not in resume.text),
        ]
    ]
    return {
        "overallScore": round(
            sum((v or 0) * w for (_, v), w in zip(values, weights)), 1
        ),
        "scoreBreakdown": values,
        "matchedSkills": matched,
        "missingRequiredSkills": missing(j.required),
        "missingPreferredSkills": missing(j.preferred),
        "uncertainSkills": uncertain,
        "formattingChecks": checks,
        "evidence": evidence,
        "warnings": warnings,
        "experience": proof,
        "job": j,
    }
