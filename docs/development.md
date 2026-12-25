# Development and release

Use Python 3.13 or 3.14 on Linux or macOS. The worker uses POSIX resource limits. Use Linux containers on Windows. Run the commands in the README from the repository root. The Playwright config starts both local servers with the activated Python environment. Local tests default to installed Chrome. Set CI=1 and install Playwright Chromium to use the bundled browser. The browser tests regenerate docs/home.png and docs/dashboard.png from synthetic data.

Regenerate fixtures with `cd backend && python samples.py && cp ../samples/sample-* ../frontend/public/`. Keep public assets synthetic. Keep the frontend lockfile in sync with package.json. Verify schema changes in both app/schemas/models.py and frontend/src/types/index.ts.

## One Vercel project

Use the repository root (`.`) as the Vercel project root. The root [vercel.json](../vercel.json) declares both services. Leave dashboard build and output overrides unset. Vite builds the frontend with `npm run build` and serves its default dist output. FastAPI loads `app.main:app` from backend.

The browser requests the same origin at `/api/v1/*`. The first rewrite sends `/api/*` to backend with the original path intact. All remaining paths go to frontend, including sample assets. The standalone FastAPI docs at /docs and /openapi.json are outside the public API rewrite. Use the direct Uvicorn server for Swagger. Both services accept public traffic. There is no server-side caller or private binding. Remove any previous VITE_API_URL setting. Never expose credentials with a VITE_ prefix.

From the repository root, run `npx vercel dev --local --listen 127.0.0.1:3000` for an unlinked smoke test, or `npx vercel dev` with a linked project. Check /api/v1/health, run Try demo at / and download the PDF. Repeat in a preview deployment to check Python packaging, parser subprocess execution, and hosted function payload limits before relying on the full 5 MiB application limit.

Standalone Vite and Docker use their respective local proxies. The Render blueprint remains an alternative backend deployment and requires a same-origin reverse proxy for this frontend.

For production, budget for simultaneous parser memory use. Apply gateway limits and shared rate limiting across replicas. In Compose the API sees nginx as its peer unless configured to trust its forwarding headers. Never trust arbitrary forwarded addresses. Review dependency licenses, pin a tested environment, audit images and exercise parser limits before handling real user data.

## Render Docker service

For a manually created service using the repository root, leave Root Directory blank and use Dockerfile Path `./Dockerfile`, Docker Build Context `.` and Health Check Path `/api/v1/health`. The root Dockerfile copies only backend dependencies and application code. Compose uses this same build context.

The Blueprint in render.yaml uses Root Directory `backend` instead. Its `./Dockerfile` and build context `.` are relative to that directory. Keep the two Dockerfiles aligned when changing dependencies or startup commands.
