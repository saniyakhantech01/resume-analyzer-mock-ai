# AI Resume Analyzer

Candidate-side resume coaching with transparent scoring. [Repository](https://github.com/saniyakhantech01/resume-analyzer-mock-ai)

## Try it

Select **Try demo** for a real comparison using the synthetic Frontend Engineer resume. No account or model key is needed. The default sample scores **74.3%** in the local test environment. Six required skills match, Docker is missing from the text, and AWS is a preferred gap. Review the excerpts before editing. A second Data Analyst pair is available in [samples](samples).

![AI Resume Analyzer landing page](docs/home.png)
![Demo results showing weighted scores and evidence](docs/dashboard.png)

## How it works

```mermaid
flowchart LR
  UI[React and TypeScript] --> API[FastAPI]
  API --> P[PDF and DOCX worker]
  P --> N[spaCy and skill rules]
  N --> S[TF-IDF and weighted scoring]
  S --> C[Coaching templates]
  S -->|Opt-in skill labels and flags| L[LLM]
  L -->|Validated plan| C
  C --> UI
  API --> R[PDF report]
```

Upload a PDF or DOCX, preview its extracted text and paste a posting. Explore skill gaps, keyword evidence, experience alignment and formatting checks in light or dark mode. Review suggested summaries, bullet edits, interview topics and a learning roadmap. Print or download the report before leaving.

The default weights are 45% required skills, 10% preferred skills, 15% keyword coverage, 20% stated experience and 10% TF-IDF cosine similarity. Missing categories redistribute proportionally. This is a candidate self-review estimate. It does not represent an employer or commercial ATS score. See [scoring](docs/scoring-methodology.md) and [architecture](docs/architecture.md).

**Frontend** uses strict TypeScript, React, Vite, Tailwind, an adapted shadcn/ui Button, Lucide, Recharts, TanStack Query, React Hook Form and Zod. **Backend** uses Python, FastAPI, Pydantic, Uvicorn, PyMuPDF, python-docx, spaCy, NumPy, scikit-learn and HTTPX.

## Run locally

Use Python 3.13 or 3.14 and Node 24. In one terminal at the repository root

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cd backend
python -m uvicorn app.main:app --reload --no-access-log
```

In another terminal

```sh
cd frontend
npm ci
npm run dev
```

Open [the app](http://localhost:5173) or [Swagger UI](http://localhost:8000/docs). For Docker Compose 2.24+ run `docker compose up --build` from the root instead. See [API examples](docs/api.md) and [deployment](docs/development.md) for the single-project Vercel setup. Run `npx vercel dev --local` from the repository root to test both services together.

## Configuration

Defaults work without a file. To customize, copy .env.example to .env at the repository root.

| Variable | Meaning |
|---|---|
| ORIGINS | Comma-separated browser origin allowlist |
| RATE_LIMIT | POST requests per minute per peer, default 30 |
| WEIGHTS | Five positive numbers in the order listed above |
| LLM_PROVIDER | mock or chat |
| LLM_URL, LLM_MODEL, LLM_KEY | Full HTTPS chat completions endpoint, compatible model and backend-only bearer token |

Chat mode expects JSON object responses. The model ranks grounded options and chooses editing strategies. The server renders the final text from templates. No user prose enters the prompt. Provider calls require consent and have a 400-token output cap and one transport retry. Failure falls back to labeled examples. Never place credentials in Vite variables.

## Verify and contribute

With the virtual environment activated and frontend packages installed

```sh
(cd backend && python -m pytest -q)
(cd frontend && npm run build && npm test)
```

Local browser tests use Chrome. CI uses Playwright Chromium. Use synthetic fixtures, include regression tests and explain changes to scoring or data handling in your pull request. Include updated screenshots for visible changes.

## Limits and future work

Read the [privacy notice](docs/privacy.md) before uploading. This English-first MVP supports selectable text, up to 5 MiB, 25 PDF pages and 60,000 extracted characters. Section recognition, candidate names, aliases and experience estimates need human review. Complex columns can lose reading order. Model output is constrained to guidance and placeholders. Planned improvements include multilingual evaluation, OCR with explicit consent, broader role vocabularies and independently reviewed scoring fixtures.

Project source is covered by the [MIT license](LICENSE). Dependencies retain their own licenses. Review PyMuPDF licensing before distribution or hosting.

## Implementation notes

1. Strict Vite build and FastAPI scaffold. Theme tokens and a local shadcn button keep UI styles shared. No database.
2. PDF and DOCX run in short-lived workers. English section and qualification patterns are heuristic. OCR is unsupported.
3. Five independent measures with proportional reweighting. Alias normalization captures limited semantic equivalence. Cosine is lexical, and explicit years are a rough proxy.
4. A constrained AI plan selects highlights, gaps and coaching strategies. Server templates preserve facts. No raw text is sent. Mock mode and provider failures produce labeled examples.
5. Dashboard and report share one view model. Results disappear on refresh. The technical percentage counts all explicitly classified skills equally.
6. Synthetic demo files follow the upload path. Stateless PDF export revalidates the report but does not attest to its authenticity.
7. Backend tests cover consent, isolation of provider inputs, invalid uploads and rate limits. Browser tests exercise responsive widths and selected WCAG A/AA rules. Manual assistive technology review remains useful.
8. CI runs Python and browser tests and builds Compose images. Hosting requires separate environment configuration.
