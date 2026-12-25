import json
import os
import re
from pathlib import Path
from typing import Literal, Protocol

import httpx
from pydantic import Field

from app.schemas.models import Advice, Model


class Plan(Model):
    focus: list[str] = Field(max_length=5)
    highlight: list[str] = Field(max_length=3)
    project: Literal["build", "audit"]
    interview: Literal["tradeoffs", "debug"]
    bullet: Literal["outcome", "scope"]
    summary: Literal["skills", "focus"]


class Provider(Protocol):
    def generate(self, data: dict) -> Plan: ...


class Mock:
    def generate(self, data):
        return Plan(
            focus=data["gaps"][:5],
            highlight=data["supported"][:3],
            project="build",
            interview="tradeoffs",
            bullet="outcome",
            summary="skills",
        )


class Chat:
    def generate(self, data):
        prompt = (Path(__file__).parents[1] / "prompts/coach.txt").read_text()
        body = {
            "model": os.environ["LLM_MODEL"],
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": json.dumps(data)},
            ],
            "max_tokens": 400,
            "response_format": {"type": "json_object"},
        }
        url = os.environ["LLM_URL"]
        if not url.startswith("https://") or len(json.dumps(body)) > 5000:
            raise ValueError
        for attempt in range(2):
            try:
                with httpx.stream(
                    "POST",
                    url,
                    json=body,
                    headers={"Authorization": "Bearer " + os.environ["LLM_KEY"]},
                    timeout=8,
                ) as r:
                    r.raise_for_status()
                    buf = bytearray()
                    for chunk in r.iter_bytes():
                        buf.extend(chunk)
                        if len(buf) > 32000:
                            raise ValueError
                    return Plan.model_validate_json(
                        json.loads(buf)["choices"][0]["message"]["content"]
                    )
            except httpx.TransportError:
                if attempt:
                    raise


def coach(r, s, consent, provider: Provider | None = None):
    data = {
        "gaps": s["missingRequiredSkills"] + s["missingPreferredSkills"],
        "supported": s["matchedSkills"],
        "checks": [i["passed"] for i in s["formattingChecks"]],
    }
    plan = Mock().generate(data)
    mode = "example"
    if consent and (provider or os.getenv("LLM_PROVIDER") == "chat"):
        try:
            candidate = (provider or Chat()).generate(data)
            for selected, allowed in [
                (candidate.focus, data["gaps"]),
                (candidate.highlight, data["supported"]),
            ]:
                if not set(selected) <= set(allowed) or (allowed and not selected):
                    raise ValueError
            plan = candidate
            mode = "live"
        except Exception:  # noqa: BLE001 - isolate provider failures from scoring
            s["warnings"].append(
                "AI unavailable or response rejected. Showing example coaching."
            )
    focus = plan.focus or plan.highlight or ["a core job responsibility"]
    terms = ", ".join(plan.highlight)
    summary = (
        ("Technical skills: " if plan.summary == "skills" else "Professional focus: ")
        + terms
        + ". [Add a verified project and its outcome.]"
        if terms
        else "[Your role] with experience in [verified skill]. [Describe a documented outcome.]"
    )
    bullets = []
    for line in (r.sections.get("experience") or r.text).splitlines():
        if re.match(r"^[-•*]\s*\w", line) and len(line) < 500:
            original = line.lstrip("-•* ")
            revised = re.sub(
                "^Worked on ", "Contributed to ", original, flags=re.IGNORECASE
            ).rstrip(".")
            bullets.append(
                {
                    "original": original,
                    "suggested": revised
                    + (
                        " — [add a verified outcome]."
                        if plan.bullet == "outcome"
                        else " — [specify your contribution and scope]."
                    ),
                }
            )
            if len(bullets) == 3:
                break
    return Advice(
        mode=mode,
        strengths=["Resume mentions " + x for x in plan.highlight]
        or ["Selectable text available for review."],
        improvementAreas=["No clear mention of " + x for x in plan.focus]
        + [
            c["label"] + " needs review"
            for c in s["formattingChecks"]
            if not c["passed"]
        ]
        or ["Check depth of evidence for each skill."],
        recommendations=[
            "If accurate, show where you used " + x + " in a project bullet."
            for x in plan.focus
        ]
        or ["Tie " + focus[0] + " to a specific result you can verify."],
        summary=summary,
        resumeSuggestions=bullets,
        learningRoadmap=[
            (
                "Build a small project using "
                if plan.project == "build"
                else "Audit an example project using "
            )
            + x
            + ". Write a test and document one limitation."
            for x in focus
        ],
        interviewTopics=[
            (
                "Explain a tradeoff involving "
                if plan.interview == "tradeoffs"
                else "Walk through debugging a failure involving "
            )
            + x
            + "."
            for x in focus
        ],
    )
