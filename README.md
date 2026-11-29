<p align="center">
  <img src="assets/tiet-logo-full.png" alt="TIET logo" width="260">
</p>

<h1 align="center">RateProf: Campus Feedback System</h1>

<p align="center">
  A verified, anonymous and abuse-resistant faculty feedback platform for Thapar Institute.<br>
  <b>UCS503 Software Engineering Project (2026-27 ODD)</b> · Thapar Institute of Engineering and Technology, Patiala<br>
  <b>Team TechNova</b> · Batch 3Q11
</p>

<p align="center">
  <a href="https://www.rateprof.tech"><b>Live app</b></a> ·
  <a href="https://kchhabra777.github.io/RateProf/"><b>Documentation</b></a> ·
  <a href="docs/user-guide.md"><b>User guide</b></a> ·
  <a href="docs/interaction-protocols.md"><b>API reference</b></a> ·
  <a href="https://www.rateprof.tech/openapi.json"><b>OpenAPI spec</b></a> ·
  <a href="docs/evaluation-report.md"><b>Evaluation report</b></a>
</p>

---

## What it is

Students at Thapar learn about teachers through WhatsApp groups and word of
mouth, where nothing is verified. RateProf lets **only verified Thapar
students** rate **only the teachers who actually taught their batch**.
Reviews are anonymous to other students but tied to a real account, so they
can be trusted. Teachers can read the feedback and reply.

## Team

| Name | Roll No. | Contribution |
| :--- | :---: | :--- |
| **Krishna Chhabra** | 1024170001 | Backend microservices, database design, atomic transactions, concurrency tests, deployment |
| **Robin Singla** | 1024170017 | OTP authentication, role detection, vote idempotency, course-offering eligibility |
| **Haritika** | 1024170015 | Frontend UI/UX, onboarding, review form and cooldown UI, faculty reply threads |

## Key features

- **Verified sign-up:** OTP sent to an `@thapar.edu` address; student or faculty role detected from the email.
- **Eligibility from real timetables:** official timetables parsed into 832 faculty and 2,937 course offerings; a student can only review teachers of their own batch.
- **Anti-spam cooldown:** one review per student, teacher and course every 21 days, enforced inside a database transaction so parallel requests cannot bypass it.
- **One vote per user:** a composite unique key makes duplicate votes impossible.
- **Recency-weighted ratings:** each review weighs $w = 1/(1 + \text{age in days}/30)$, plus a separate current-semester (180-day) rating.
- **Anonymous to peers:** identity is known to the system for cooldown and eligibility, never shown to other students.
- **Two-way dialogue:** faculty reply to reviews with a verified badge.
- **AI summaries:** Google Gemini condenses reviews into teaching, grading, approachability, workload and overall. Can be switched off.
- **Moderation and admin:** flags, faculty and course management, CR approvals, semester rollover.

## Architecture

```text
Browser ── React 19 + Vite SPA (hosted on Vercel)
   │  /api/* rewrites
   ▼
API Gateway (Express :8000) ── verifies session, rate limits, security headers
   ├──► auth-service (:5001)          users, OTP, roles, profiles, courses, support forum, admin
   └──► feedback-microservice (:5000) reviews, votes, replies, flags, ratings, tags, AI summary
                    │
                    ▼
        PostgreSQL (Neon) via Prisma
```

Full write-up: [docs/system-architecture.md](docs/system-architecture.md).

## Deployment

| Part | Hosted on |
| :--- | :--- |
| Frontend | **Vercel**, custom domain [rateprof.tech](https://www.rateprof.tech) (backup: [campus-feedback-system.vercel.app](https://campus-feedback-system.vercel.app)) |
| Gateway and services | **AWS EC2**, kept alive and auto-restarted by PM2, behind **Caddy** (HTTPS with a Let's Encrypt certificate at `api.rateprof.tech`; the gateway itself only listens inside the server) |
| Database | Neon serverless PostgreSQL |
| Secondary API deployment | **Render** (free tier): [campus-feedback-system.onrender.com/health](https://campus-feedback-system.onrender.com/health). Same code, deployed from `main`; sleeps when idle, so the first request can take about 30 s |
| Docs | GitHub Pages (MkDocs Material) |

Every push to `main` deploys the backend through GitHub Actions
([deploy-aws.yml](.github/workflows/deploy-aws.yml)); the job fails if any
service does not come back online. **AI kill switch:** remove
`GEMINI_API_KEY` from the server environment and redeploy. AI summaries then
show as unavailable and everything else keeps working.

## Run it locally

**Needs:** Node.js 20+, a PostgreSQL database (or a Neon URL), optionally a Gemini API key.

```bash
# 1. Environment files
cp .env.example .env
cp auth-service/.env.example auth-service/.env
cp feedback-microservice/.env.example feedback-microservice/.env
cp gateway/.env.example gateway/.env

# 2. Install everything
npm run install:all        # or: make install

# 3. Start all services and the frontend
npm run dev                # or: make dev
```

| Service | URL |
| :--- | :--- |
| Frontend | http://localhost:5173 |
| API gateway | http://localhost:8000 |
| Feedback service | http://localhost:5000 |
| Auth service | http://localhost:5001 |

**Tests:** `make test` runs the concurrency and atomic-transaction suite
([results](docs/concurrency-benchmarks.md)).

## Repository layout

```text
frontend/               React app
gateway/                API gateway
auth-service/           Auth, profiles, courses, admin  (+ tests: test-*.js)
feedback-microservice/  Reviews, votes, ratings, AI summary
data-pipeline/          Timetable parsers and the raw timetable CSVs
docs/                   Documentation site source (MkDocs)
journals/               Weekly work journals, one folder per member
reports/                Proposal, prototype report and progress report
.github/workflows/      Backend deploy and docs publishing
```

Every file and folder is described in [MANIFEST.md](MANIFEST.md).

## Documentation

| Document | Link |
| :--- | :--- |
| User guide and tutorial | [docs/user-guide.md](docs/user-guide.md) |
| API reference | [docs/interaction-protocols.md](docs/interaction-protocols.md) |
| OpenAPI 3 spec (machine-readable) | [rateprof.tech/openapi.json](https://www.rateprof.tech/openapi.json), generated by [docs/generate_openapi.py](docs/generate_openapi.py) |
| Architecture | [docs/system-architecture.md](docs/system-architecture.md) |
| Transactions and rating maths | [docs/atomic-transactions.md](docs/atomic-transactions.md) |
| Concurrency benchmarks | [docs/concurrency-benchmarks.md](docs/concurrency-benchmarks.md) |
| AI summaries | [docs/ai-insights-synthesis.md](docs/ai-insights-synthesis.md) |
| Weekly journals | [journals/](journals/) |
| Project proposal | [reports/project-proposal/main.tex](reports/project-proposal/main.tex) |
| Progress report | [reports/UCS503_Project_Progress_Report_MOM0817.pdf](reports/UCS503_Project_Progress_Report_MOM0817.pdf) |
| Evaluation report | [docs/evaluation-report.md](docs/evaluation-report.md) ([PDF](docs/evaluation-report.pdf)) |

## License

[MIT](LICENSE) © 2026 Team TechNova
