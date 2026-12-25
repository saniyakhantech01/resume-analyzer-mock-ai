import re

import spacy

from app.schemas.models import Input, Job

nlp = spacy.blank("en")
aliases = {
    "React": r"react(?:\.?js)?",
    "JavaScript": r"javascript|js",
    "PostgreSQL": "postgres(?:ql)?",
    "Node.js": r"node\.?js",
    "Machine learning": "machine learning|ml",
    "AWS": "aws|amazon web services",
    "Kubernetes": "kubernetes|k8s",
    "CI/CD": "ci/cd|continuous integration",
    "TypeScript": "typescript|ts",
}
for term in [
    "Python",
    "Java",
    "C++",
    "C#",
    "Go",
    "Rust",
    "Ruby",
    "PHP",
    "HTML",
    "CSS",
    "SQL",
    "MySQL",
    "MongoDB",
    "Redis",
    "Git",
    "GitHub",
    "Docker",
    "Azure",
    "GCP",
    "Flask",
    "Django",
    "FastAPI",
    "Vue",
    "Angular",
    "Next.js",
    "Tailwind",
    "GraphQL",
    "REST",
    "TensorFlow",
    "PyTorch",
    "NumPy",
    "pandas",
    "scikit-learn",
    "NLP",
    "Excel",
    "Tableau",
    "Power BI",
    "Linux",
    "Spark",
    "Kafka",
    "Terraform",
    "Figma",
    "Agile",
    "Scrum",
    "Testing",
    "Jest",
    "Spring Boot",
]:
    aliases[term] = re.escape(term)
patterns = {
    k: re.compile(
        r"(?<![\w+#])(?:" + v + r")(?![\w+#])", re.IGNORECASE if k != "Go" else 0
    )
    for k, v in aliases.items()
}


def skills(text):
    return [k for k, p in patterns.items() if p.search(text)]


# Only professional vocabulary enters keyword and similarity scores.
vocabulary = {
    "api",
    "apis",
    "development",
    "developer",
    "engineer",
    "engineering",
    "analyst",
    "scientist",
    "data",
    "science",
    "analytics",
    "visualization",
    "database",
    "databases",
    "frontend",
    "backend",
    "design",
    "designer",
    "systems",
    "distributed",
    "cloud",
    "infrastructure",
    "architecture",
    "automation",
    "deployment",
    "pipelines",
    "software",
    "mobile",
    "web",
    "applications",
    "application",
    "services",
    "microservices",
    "testing",
    "tests",
    "unit",
    "integration",
    "quality",
    "performance",
    "debugging",
    "security",
    "reliability",
    "monitoring",
    "reporting",
    "dashboard",
    "dashboards",
    "build",
    "maintain",
    "projects",
    "project",
    "accessible",
    "accessibility",
    "responsive",
    "product",
    "management",
    "manager",
    "planning",
    "agile",
    "team",
    "collaboration",
    "communication",
    "teamwork",
    "leadership",
    "support",
    "documentation",
    "customer",
    "business",
    "analysis",
    "research",
    "statistical",
    "statistics",
    "models",
    "modeling",
    "algorithms",
    "structures",
    "optimization",
    "scalable",
    "programming",
    "code",
    "reviews",
    "containerization",
    "networking",
    "delivery",
    "tools",
    "version",
    "control",
    "fullstack",
    "stack",
    "etl",
    "warehouse",
    "warehouses",
    "queries",
    "training",
    "prediction",
}
vocabulary.update(
    re.sub(r"\W", "", k.replace("+", "plus").replace("#", "sharp")).lower()
    for k in aliases
)


def professional(text):
    return "\n".join(
        line
        for line in text.splitlines()
        if not re.search(
            r"(?i)^(?:\s*[-*•]?\s*)(?:age|gender|religion|nationality|citizenship|date of birth|marital status|ethnicity|race|pronouns)\b|\byears? old\b|@|https?://",
            line,
        )
    )


def tokens(text):
    for k, p in patterns.items():
        text = p.sub(
            re.sub(r"\W", "", k.replace("+", "plus").replace("#", "sharp")), text
        )
    return [t.lower_ for t in nlp.make_doc(text) if t.lower_ in vocabulary]


def years(text):
    values = re.findall(
        r"\b(\d{1,2})\+?(?:\s*[-–]\s*\d+)?\s*(?:years?|yrs?)\b", text, re.IGNORECASE
    )
    return max(map(int, values), default=None)


def job(data: Input):
    text = professional(data.description)
    levels = {}
    mode = "other"
    edu = []
    tasks = []
    experience = []
    first = text.partition("\n")[0]
    title = data.title or (
        re.sub("^(job title|role): *", "", first, flags=re.IGNORECASE)
        if re.search(
            r"\b(engineer|developer|analyst|manager|scientist|designer|architect|specialist)\b",
            first,
            re.IGNORECASE,
        )
        else None
    )
    for line in re.split(
        r"[\n;]|(?<=\.)\s+|,\s*(?=(?:preferred|required|optional|nice to have)\b)",
        text,
        flags=re.IGNORECASE,
    ):
        s = line.lower().strip()
        if not s:
            continue
        level = mode
        if re.search(r"preferred|bonus|optional|nice.to.have|a plus|not required", s):
            level = "preferred"
        elif re.search(r"require|must|essential|minimum|qualifications", s):
            level = "required"
        elif re.search(r"responsibilit|duties|you will", s):
            level = "tasks"
        if s.endswith(":") or (not skills(line) and len(s) < 40 and years(s) is None):
            mode = level
        if level == "tasks":
            tasks.append(line)
        if re.search(r"degree|bachelor|master|ph\.?d|diploma|b\.tech", s):
            edu.append(line)
        if level != "preferred" and years(s) is not None:
            experience.append(years(s))
        for k in skills(line):
            levels[k] = max(
                levels.get(k, 0), {"required": 2, "preferred": 1}.get(level, 0)
            )
    groups = [[k for k, v in levels.items() if v == i] for i in range(3)]
    return Job(
        title=title,
        required=groups[2],
        preferred=groups[1],
        other=groups[0],
        years=max(experience, default=None),
        education=edu,
        responsibilities=tasks,
        softSkills=re.findall(
            r"\b(?:communication|leadership|collaboration|teamwork|problem.solving|adaptability)\b",
            text,
            re.IGNORECASE,
        ),
        keywords=list(
            dict.fromkeys(
                t
                for t in tokens(text)
                if t
                not in [
                    "required",
                    "requirements",
                    "preferred",
                    "qualifications",
                    "years",
                    "optional",
                    "responsibilities",
                    "job",
                    "title",
                ]
            )
        )[:60],
    )
