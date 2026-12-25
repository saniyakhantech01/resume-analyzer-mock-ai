from pathlib import Path

from app.services.report import pdf

root = Path(__file__).resolve().parents[1]
for suffix, title, stack, missing in [
    ("", "Frontend Engineer", "React, TypeScript, CSS, Git, REST, Jest", "Docker"),
    ("-data", "Data Analyst", "Python, SQL, Tableau, Excel", "Power BI"),
]:
    rows = [
        ("h1", "Alex Rivera"),
        ("p", title + " | Synthetic example"),
        ("h2", "Summary"),
        ("p", "3 years of experience building accessible reporting dashboards."),
        ("h2", "Skills"),
        ("p", stack),
        ("h2", "Experience"),
        ("p", title + " at Example Studio"),
        ("p", "- Worked on reporting dashboards using " + stack.split(",")[0] + "."),
        ("p", "- Added tests for monthly reports."),
        ("h2", "Education"),
        ("p", "BSc Computer Science"),
    ]
    name = "sample" + suffix
    (root / "samples" / (name + "-resume.pdf")).write_bytes(pdf(rows))
    (root / "samples" / (name + "-job-description.txt")).write_text(
        f"{title}\nRequired: {stack}, {missing}\n2 years of experience\nPreferred: AWS, Git\nResponsibilities:\nBuild accessible reporting dashboards.\nMaintain tests and support team communication."
    )
