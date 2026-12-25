# Development and release

Use Python 3.13 or 3.14 on Linux or macOS. The worker uses POSIX resource limits. Use Linux containers on Windows. Run the commands in the README from the repository root. The Playwright config starts both local servers with the activated Python environment. Local tests default to installed Chrome. Set CI=1 and install Playwright Chromium to use the bundled browser. The browser tests regenerate docs/home.png and docs/dashboard.png from synthetic data.

Regenerate fixtures with `cd backend && python samples.py && cp ../samples/sample-* ../frontend/public/`. Keep public assets synthetic. Keep the frontend lockfile in sync with package.json. Verify schema changes in both app/schemas/models.py and frontend/src/types/index.ts.

For separate hosting, deploy the backend Dockerfile with the root Render blueprint. Set ORIGINS to the exact HTTPS frontend origin without a trailing slash. Use frontend as the Vercel project root. Set VITE_API_URL to the HTTPS backend origin without a trailing slash or /api suffix before building. Preview origins need separate allowlisting. Health reports configuration only. Test the demo and an export before enabling external coaching.

For production, budget for simultaneous parser memory use. Apply gateway limits and shared rate limiting across replicas. In Compose the API sees nginx as its peer unless configured to trust its forwarding headers. Never trust arbitrary forwarded addresses. Review dependency licenses, pin a tested environment, audit images and exercise parser limits before handling real user data.
