# MANIFEST

What each top-level file and folder in this repository is for.

## Application

| Path | Purpose |
| :--- | :--- |
| `frontend/` | React 19 + Vite single-page app (port 5173). Built and hosted on Vercel. |
| `gateway/` | Express API gateway (port 8000). Verifies sessions, rate limits, forwards to services. |
| `auth-service/` | Users, OTP login, roles, student/teacher profiles, course offerings, support forum, admin (port 5001 locally, 6001 on EC2). |
| `auth-service/prisma/` | Database schema and migrations for the auth service. |
| `auth-service/src/scripts/` | One-off data scripts: timetable seeding, electives, batch fixes. |
| `auth-service/test-*.js` | Concurrency, roles, cohort and end-to-end test scripts. |
| `feedback-microservice/` | Reviews, votes, replies, flags, ratings, community tags, Gemini summaries (port 5000 locally, 6002 on EC2). |

## Data ingestion

| Path | Purpose |
| :--- | :--- |
| `parse_thapar_timetable.py`, `parse_all_thapar_timetables.py` | Parse official Thapar timetables into teacher–course–batch offerings. |
| `generate_seed_json.py`, `group_summary.py` | Turn parsed timetables into seed data; summarise batches. |
| `timetable_*.csv`, `thapar_parsed_offerings.json` | Raw timetable exports and parsed output. |

## Build, deploy and tooling

| Path | Purpose |
| :--- | :--- |
| `package.json` | Root scripts: `npm run dev` starts all services and the frontend. |
| `Makefile` | `make dev`, `make test`, `make docs`, `make install`. |
| `vercel.json` | Vercel build settings and `/api` rewrites to the backend. |
| `deploy-aws.sh` | Runs on EC2: writes `.env` from secrets, installs, starts services with PM2, health check. |
| `.github/workflows/deploy-aws.yml` | Deploys the backend to EC2 on every push to `main`. |
| `.github/workflows/mkdocs.yml` | Builds and publishes the documentation site. |
| `render.yaml` | Earlier Render deployment (replaced by AWS EC2). |
| `.env.example` | Template for local environment variables. Real `.env` files are never committed. |

## Documentation

| Path | Purpose |
| :--- | :--- |
| `README.md` | Overview, team, features, quickstart. |
| `LICENSE` | MIT licence. |
| `MANIFEST.md` | This file. |
| `docs/` | MkDocs source: architecture, API reference, maths, benchmarks, user guide, evaluation report. |
| `mkdocs.yml`, `pyproject.toml` | Docs site configuration and Python dependencies. |
| `journals/` | Weekly work journals, one folder per team member. |
| `project-proposal/`, `project-report-prototype-stage/` | LaTeX sources of the academic reports. |
| `UCS503_Project_Progress_Report_MOM0817.pdf` | Progress report. |
| `assets/` | Logos and stylesheet overrides. |
