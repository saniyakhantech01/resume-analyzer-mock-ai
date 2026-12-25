import { labels, type Analysis } from "../types";
import { Meter, Ring } from "../components/Score";
import { Button } from "../components/ui/button";
import { download } from "../services/api";
import { useMutation } from "@tanstack/react-query";
function List({ name, items }: { name: string; items: string[] }) {
  return (
    <section>
      <h3>{name}</h3>
      {items.length ? (
        <ul>
          {items.map((x, i) => (
            <li key={i}>{x}</li>
          ))}
        </ul>
      ) : (
        <p>None identified</p>
      )}
    </section>
  );
}
export function Results({
  a,
  report,
  toggle,
  start,
}: {
  a: Analysis;
  report: boolean;
  toggle: () => void;
  start: () => void;
}) {
  const pdf = useMutation({ mutationFn: download });
  const skills = [...a.job.required, ...a.job.preferred];
  return (
    <div className="wrap py-10">
      <span className="eyebrow">
        {report ? "Detailed report" : "Analysis dashboard"}
      </span>
      <h1>{a.job.title || "Resume match"}</h1>
      <div className="flex flex-wrap gap-2 my-5 print:hidden">
        <Button onClick={toggle}>{report ? "Dashboard" : "View report"}</Button>
        {report && (
          <>
            <Button variant="outline" onClick={() => window.print()}>
              Print
            </Button>
            <Button disabled={pdf.isPending} onClick={() => pdf.mutate(a)}>
              Download PDF
            </Button>
          </>
        )}
        <Button variant="outline" onClick={start}>
          Analyze another resume
        </Button>
      </div>
      {pdf.error && <p role="alert">{pdf.error.message}</p>}
      {a.warnings.map((w) => (
        <p key={w}>{w}</p>
      ))}
      <div className="grid md:grid-cols-2 gap-5 my-6">
        <article className="panel">
          <h2>Job compatibility · {a.overallScore}%</h2>
          <Ring value={a.overallScore} />
          <Meter
            name="Technical skill match"
            value={
              skills.length
                ? (100 *
                    skills.filter((k) => a.matchedSkills.includes(k)).length) /
                  skills.length
                : null
            }
          />
          {a.evidence.map((e) => (
            <Meter
              key={e.category}
              name={labels[e.category]}
              value={a.scoreBreakdown[e.category]}
            />
          ))}
        </article>
        <article className="panel">
          <h2>Skill coverage</h2>
          <div className="flex gap-2 flex-wrap">
            {a.matchedSkills.map((k) => (
              <span key={k} className="chip">
                {k}
              </span>
            ))}
            {!a.matchedSkills.length && "No direct matches"}
          </div>
          <List name="Missing required" items={a.missingRequiredSkills} />
          <List name="Missing preferred" items={a.missingPreferredSkills} />
          <List name="Uncertain or unclassified" items={a.uncertainSkills} />
          <List name="Relevant resume evidence" items={a.experience} />
        </article>
        <article className="panel">
          <h2>Score evidence</h2>
          {a.evidence.map((e) => (
            <section key={e.category}>
              <h3>
                {labels[e.category]} · {e.weight}% weight
              </h3>
              <p>{e.detail}</p>
            </section>
          ))}
        </article>
        <article className="panel">
          <h2>ATS formatting checklist</h2>
          {a.formattingChecks.map((c) => (
            <p key={c.label}>
              {c.passed ? "✓ Pass" : "Review"} · {c.label}
            </p>
          ))}
          <List name="Responsibilities" items={a.job.responsibilities} />
          <List name="Education requested" items={a.job.education} />
          <List name="Soft skills" items={a.job.softSkills} />
        </article>
      </div>
      <h2>
        {a.mode === "live"
          ? "AI-guided coaching"
          : "Example coaching · no live AI"}
      </h2>
      <p>
        Verify each suggestion and replace brackets only with documented facts.
      </p>
      <div className="grid md:grid-cols-2 gap-5 mt-5">
        <article className="panel">
          <List name="Strengths" items={a.strengths} />
          <List name="Areas to improve" items={a.improvementAreas} />
          <List name="Recommended edits" items={a.recommendations} />
        </article>
        <article className="panel">
          <List name="Learning roadmap" items={a.learningRoadmap} />
          <List name="Interview preparation" items={a.interviewTopics} />
        </article>
        <article className="panel md:col-span-2">
          <h2>Suggested summary</h2>
          <p>{a.summary}</p>
          <h3>Bullet improvements</h3>
          {!a.resumeSuggestions.length && (
            <p>
              No short marked bullets found. Start with an action, then add
              context and a verified result.
            </p>
          )}
          {a.resumeSuggestions.map((x, i) => (
            <div key={i} className="grid md:grid-cols-2 gap-5 border-t py-3">
              <p>Original · {x.original}</p>
              <p>Suggested · {x.suggested}</p>
            </div>
          ))}
        </article>
      </div>
    </div>
  );
}
