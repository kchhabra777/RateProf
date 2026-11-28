# MANIFEST

What each top-level file and folder in this repository is for.

## Application

| Path | Purpose |
| :--- | :--- |
| `frontend/` | React 19 + Vite single-page app (port 5173). Built and hosted on Vercel. |
| `gateway/` | Express API gateway (port 8000). Verifies sessions, rate limits, forwards to services. |
| `auth-service/` | Users, OTP login, roles, student/teacher profiles, course offerings, support forum, admin (port 5001 locally, 6001 on EC2). |
| `auth-service/prisma/` | Database schema and migrations for the auth service. |
| `auth-service/src/scripts/` | Data scripts: timetable seeding, electives, batch and teacher updates. |
| `auth-service/test-*.js` | Concurrency, roles, cohort and end-to-end test scripts. |
| `feedback-microservice/` | Reviews, votes, replies, flags, ratings, community tags, Gemini summaries (port 5000 locally, 6002 on EC2). |

## Data ingestion

| Path | Purpose |
| :--- | :--- |
| `data-pipeline/parse_all_thapar_timetables.py` | Parses all official Thapar timetables into teacher–course–batch offerings and writes the seed data into `auth-service/src/scripts/`. Run with `python data-pipeline/parse_all_thapar_timetables.py`. |
| `data-pipeline/parse_thapar_timetable.py` | Earlier single-year parser. |
| `data-pipeline/generate_seed_json.py`, `data-pipeline/group_summary.py` | Turn parsed timetables into seed data; summarise batches. |
| `data-pipeline/timetables/` | Raw timetable CSV exports (1st–4th year, PG). |
| `data-pipeline/thapar_parsed_offerings.json` | Parsed offerings output. |

## Build, deploy and tooling

| Path | Purpose |
| :--- | :--- |
| `package.json` | Root scripts: `npm run dev` starts all services and the frontend. |
| `Makefile` | `make dev`, `make test`, `make docs`, `make install`. |
| `vercel.json` | Vercel build settings and `/api` rewrites to the backend. |
| `deploy-aws.sh` | Runs on EC2: writes `.env` from secrets, installs, starts services with PM2, health check, and sets up Caddy for HTTPS at `api.rateprof.tech`. |
| `.github/workflows/deploy-aws.yml` | Deploys the backend to EC2 on every push to `main`. |
| `.github/workflows/mkdocs.yml` | Builds and publishes the documentation site. |
| `.env.example` | Template for local environment variables. Real `.env` files are never committed. |

## Documentation

| Path | Purpose |
| :--- | :--- |
| `README.md` | Overview, team, features, quickstart. |
| `LICENSE` | MIT licence. |
| `MANIFEST.md` | This file. |
| `docs/` | MkDocs source: architecture, API reference, maths, benchmarks, user guide, evaluation report. |
| `mkdocs.yml`, `pyproject.toml` | Docs site configuration and Python dependencies. |
| `docs/generate_openapi.py` | Generates `frontend/public/openapi.json`, served at https://www.rateprof.tech/openapi.json. |
| `docs/vercel.json`, `docs/frontend/vercel.json` | Copied into the `gh-pages` docs branch so Vercel skips building it. |
| `journals/` | Weekly work journals, one folder per team member. |
| `reports/project-proposal/`, `reports/project-report-prototype-stage/` | LaTeX sources of the proposal and prototype report. |
| `reports/UCS503_Project_Progress_Report_MOM0817.pdf` | Progress report. |
| `assets/` | Logos and stylesheet overrides. |
