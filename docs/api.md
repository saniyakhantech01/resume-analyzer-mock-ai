# API v1

Start the server and visit [Swagger UI](http://localhost:8000/docs) or [OpenAPI JSON](http://localhost:8000/openapi.json) for all nested schemas.

| Method and path | Body | Success |
|---|---|---|
| GET /api/v1/health | None | status and whether chat is configured |
| POST /api/v1/resume/parse | multipart file | text, name estimate, sections and skills |
| POST /api/v1/job-description/analyze | JSON description and optional title | Job |
| POST /api/v1/analyze | multipart file, description, optional title and consent (false by default) | Analysis |
| POST /api/v1/report/generate | JSON Analysis | application/pdf |

The description accepts 10–12,000 characters. Titles accept up to 120. Files must be PDF or DOCX up to 5 MiB. Scores are percentages. A null component means unavailable. The evidence array gives effective percentage weights. Mode is example or live. The report accepts up to 350,000 serialized characters within a 400,000-byte request.

From the repository root with synthetic data only

```sh
curl -fsS -F file=@samples/sample-resume.pdf \
  -F 'description=<samples/sample-job-description.txt' \
  http://localhost:8000/api/v1/analyze > /tmp/example-analysis.json
curl -fsS -H 'Content-Type: application/json' \
  --data-binary @/tmp/example-analysis.json \
  http://localhost:8000/api/v1/report/generate -o /tmp/example-report.pdf
```

Errors have the form `{"error":{"status":422,"message":"..."}}`. Check X-Request-ID for diagnostics. Expect 413 for size limits, 415 for signature mismatch, 422 for validation or unreadable documents, 429 for rate limits and 503 when slots are busy. Provider failure returns a successful analysis with warnings and example coaching.
