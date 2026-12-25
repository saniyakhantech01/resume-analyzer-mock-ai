import {
  ArrowRight,
  FileUp,
  ScanText,
  ChartNoAxesCombined,
  ShieldCheck,
  Play,
  Sparkles,
  Check,
  LockKeyhole,
} from "lucide-react";
import { Button } from "../components/ui/button";
import { Ring, Meter } from "../components/Score";
export function Home({ start, demo }: { start: () => void; demo: () => void }) {
  return (
    <>
      <section className="hero">
        <div className="wrap grid lg:grid-cols-[1.1fr_1fr] items-center gap-14 py-16 lg:py-24">
          <div>
            <span className="badge">
              <Sparkles size={15} /> AI-powered resume analysis
            </span>
            <h1 className="mt-6 text-[clamp(2.7rem,5.2vw,4.65rem)] font-bold leading-[1.06] tracking-[-.062em]">
              See how your
              <br />
              resume <span>matches.</span>
            </h1>
            <p className="text-lg leading-8 max-w-lg my-6">
              Compare your resume with a job description. Find missing skills,
              check keywords, and get practical suggestions for your next
              application.
            </p>
            <div className="flex flex-wrap gap-3">
              <Button onClick={start}>
                Analyze resume <ArrowRight size={18} />
              </Button>
              <Button variant="outline" onClick={demo}>
                <Play size={16} />
                Try demo
              </Button>
            </div>
            <p className="flex gap-2 items-center text-sm mt-5">
              <ShieldCheck size={16} />
              No signup · No resume storage
            </p>
          </div>
          <div className="illustration">
            <div className="panel shadow-xl shadow-indigo-900/10 relative">
              <div className="flex justify-between items-center border-b pb-5">
                <strong>Match overview</strong>
                <small className="badge">Example</small>
              </div>
              <div className="flex gap-5 items-center pt-5">
                <Ring value={86} />
                <div>
                  <p className="text-sm">Job compatibility</p>
                  <h2 className="text-xl mt-1">Frontend Engineer</h2>
                  <span className="sr-only">86%</span>
                </div>
              </div>
              <Meter name="Technical skills" value={92} />
              <Meter name="Keyword coverage" value={84} />
              <Meter name="Experience alignment" value={80} />
              <div className="flex flex-wrap gap-2 pt-2">
                {["React", "TypeScript", "Git"].map((x) => (
                  <span className="chip" key={x}>
                    <Check size={14} />
                    {x}
                  </span>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>
      <section id="how" className="wrap py-16">
        <span className="eyebrow">How it works</span>
        <h2 className="text-3xl mt-2">Three steps to a clearer resume</h2>
        <div className="grid md:grid-cols-3 gap-6 mt-8">
          {[FileUp, ScanText, ChartNoAxesCombined].map((Icon, i) => (
            <article key={i} className="panel">
              <Icon className="accent mb-5" />
              <h3>
                {
                  [
                    "Upload your resume",
                    "Add the job description",
                    "Explore your report",
                  ][i]
                }
              </h3>
              <p>
                {
                  [
                    "Preview text from your PDF or DOCX and check its structure.",
                    "Separate essential skills from preferred tools and compare relevant terms.",
                    "Review the evidence, edit bullet points, and plan what to learn next.",
                  ][i]
                }
              </p>
            </article>
          ))}
        </div>
      </section>
      <section className="wrap grid md:grid-cols-2 gap-12 pb-20">
        <article id="privacy">
          <LockKeyhole className="accent mb-3" />
          <h2>Private by default</h2>
          <p>
            Files are processed temporarily on the server. Closing or refreshing
            clears your results here. Optional external coaching sends only
            skill labels and checklist flags with consent. The provider may
            retain those inputs. Leave it off for local analysis.
          </p>
        </article>
        <article id="faq">
          <h2>Frequently asked questions</h2>
          {[
            [
              "Is this an ATS score?",
              "No. It’s a weighted comparison for your own review. Employers use different criteria.",
            ],
            [
              "What does a missing skill mean?",
              "We found no clear matching term. You may have that experience under another name.",
            ],
            [
              "Do I need an AI key?",
              "No. Scoring runs independently. Example coaching is labeled and works without a key.",
            ],
          ].map(([q, a]) => (
            <details key={q}>
              <summary>{q}</summary>
              <p>{a}</p>
            </details>
          ))}
        </article>
      </section>
    </>
  );
}
