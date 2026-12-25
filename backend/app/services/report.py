from html import escape
from threading import Lock

import pymupdf

from app.schemas.models import Analysis

render_lock = Lock()


def pdf(rows):
    with render_lock:
        return render(rows)


def render(rows):
    html = ""
    for tag, value in rows:
        html += f"<{tag}>{escape(str(value))}</{tag}>"
    story = pymupdf.Story(
        html=html,
        user_css="body{font-family:sans-serif;color:#172245;font-size:10pt;line-height:1.4}h1{font-size:23pt}h2{color:#4938bf;font-size:14pt}p{margin:5pt 0}",
    )
    import io

    buf = io.BytesIO()
    writer = pymupdf.DocumentWriter(buf)
    for _ in range(30):
        dev = writer.begin_page(pymupdf.paper_rect("a4"))
        more, _ = story.place(pymupdf.Rect(44, 40, 550, 797))
        story.draw(dev)
        writer.end_page()
        if not more:
            break
    writer.close()
    if more:
        raise ValueError
    return buf.getvalue()


def report(a: Analysis):
    rows = [
        ("h1", "AI Resume Analyzer"),
        ("h2", f"{a.job.title or 'Job compatibility'} · {a.overallScore}%"),
        ("p", a.mode.upper() + " coaching · Verify all suggested edits."),
    ]

    def section(title, lines):
        if lines:
            rows.extend([("h2", title)] + [("p", line) for line in lines])

    section("Interpretation", a.warnings)
    for e in a.evidence:
        v = getattr(a.scoreBreakdown, e.category)
        import re

        label = re.sub("([A-Z])", r" \1", e.category).capitalize()
        section(
            label + " · " + ("N/A" if v is None else f"{v:.1f}%"),
            [f"{e.weight}% weight. " + e.detail],
        )
    for name, items in [
        ("Matched", a.matchedSkills),
        ("Required gaps", a.missingRequiredSkills),
        ("Preferred gaps", a.missingPreferredSkills),
        ("Uncertain", a.uncertainSkills),
        ("Evidence", a.experience),
        (
            "Formatting",
            [
                ("Pass" if c.passed else "Review") + " · " + c.label
                for c in a.formattingChecks
            ],
        ),
        ("Strengths", a.strengths),
        ("Areas for improvement", a.improvementAreas),
        ("Recommendations", a.recommendations),
        ("Summary draft", [a.summary]),
        (
            "Bullet edits",
            [
                f"Original: {x.original}   Suggested: {x.suggested}"
                for x in a.resumeSuggestions
            ],
        ),
        ("Learning roadmap", a.learningRoadmap),
        ("Interview topics", a.interviewTopics),
    ]:
        section(
            name,
            [", ".join(items)]
            if items
            and name in {"Matched", "Required gaps", "Preferred gaps", "Uncertain"}
            else items,
        )
    return pdf(rows)
