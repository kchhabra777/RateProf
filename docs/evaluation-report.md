# RateProf: Evaluation Report

**UCS503 Software Engineering, 2026-27 ODD** · Thapar Institute of Engineering and Technology
**Team TechNova, batch 3Q11:** Krishna Chhabra (1024170001), Robin Singla (1024170017), Haritika (1024170015)
**Live:** <https://www.rateprof.tech> · **Repo:** <https://github.com/kchhabra777/RateProf> · **Docs:** <https://kchhabra777.github.io/RateProf/>

This report follows the evaluation checklist given in class: documentation
chores first, then the five criteria (conceptual strength, contractual
completeness and consistency, span and fitness of evaluation, principles of
SE in implementation, and how often the work was revisited). Section 7 covers
deployment, as asked for projects hosted on Vercel.

---

## 1. Documentation chores

| Item | Where | Status |
| :--- | :--- | :---: |
| README | [`README.md`](https://github.com/kchhabra777/RateProf/blob/main/README.md): team, features, structure, quickstart | Done |
| MANIFEST | [`MANIFEST.md`](https://github.com/kchhabra777/RateProf/blob/main/MANIFEST.md): every top-level file and folder and what it is for | Done |
| LICENCE | [`LICENSE`](https://github.com/kchhabra777/RateProf/blob/main/LICENSE): MIT | Done |
| Guide / usage (install) | [README → Run it locally](https://github.com/kchhabra777/RateProf#run-it-locally) | Done |
| Tutorial | [`docs/user-guide.md`](https://github.com/kchhabra777/RateProf/blob/main/docs/user-guide.md): step-by-step for students, faculty and admins | Done |
| API reference | [`docs/interaction-protocols.md`](https://github.com/kchhabra777/RateProf/blob/main/docs/interaction-protocols.md): route matrix and auth protocol | Done |
| OpenAPI 3 spec | <https://www.rateprof.tech/openapi.json>: 71 operations with auth, roles, limits and example bodies, for automated tests | Live |
| Blog / journal | [`journals/`](https://github.com/kchhabra777/RateProf/tree/main/journals): one folder per member, 15 weekly entries in the course's ticket-resolution format (error, context, observation, solution, why) | Done |
| Documentation site | MkDocs Material, built by GitHub Actions: <https://kchhabra777.github.io/RateProf/> | Live |
| Academic: proposal | [`reports/project-proposal/main.tex`](https://github.com/kchhabra777/RateProf/blob/main/reports/project-proposal/main.tex) (LaTeX source) | Source only |
| Academic: progress report | [`reports/UCS503_Project_Progress_Report_MOM0817.pdf`](https://github.com/kchhabra777/RateProf/blob/main/reports/UCS503_Project_Progress_Report_MOM0817.pdf) | Done |
| Academic: submission | This report ([md](https://github.com/kchhabra777/RateProf/blob/main/docs/evaluation-report.md) / [pdf](https://github.com/kchhabra777/RateProf/blob/main/docs/evaluation-report.pdf)) | Done |

Supporting design documents in `docs/`: system architecture, atomic
transactions and the rating maths, concurrency benchmarks, AI summary design,
Clerk third-party authentication, project selection criteria.

---

## 2. Conceptual strength: how well researched, how well grounded

**The problem is real and local.** Thapar's official feedback form runs once
a semester, results are not shown to students, and faculty see them late.
Students fill the gap with WhatsApp groups and senior advice, which is
unverified and easy to manipulate. Public sites (RateMyProfessors-style)
have the same flaw at scale: no proof that a reviewer was ever in the class.

**Grounded in real institutional data, not mock data.**

- We parsed the official year-wise timetables (1st–4th year and PG, 10 CSV
  files) with `data-pipeline/parse_all_thapar_timetables.py` into **832 faculty and 2,937
  course offerings**, each mapped to teacher, course code, batch and
  L/T/P type.
- Roll-number prefixes (1026 → 1st year … 1023 → 4th year) and Thapar's
  official branch list drive onboarding, so a student's batch decides which
  teachers they may review.
- Class representatives can correct course data through an in-app suggestion
  flow with one-click admin approval, so the data improves from the people
  who know it.

**Grounded in known techniques.**

| Concern | Technique used | Why |
| :--- | :--- | :--- |
| Identity | OTP to `@thapar.edu`, then Clerk session | Proves mailbox ownership without storing anything sensitive in the client |
| Spam / bombing | 21-day cooldown per (student, teacher, course), inside a DB transaction | A rate limit that cannot be raced by parallel requests |
| Double voting | Composite unique key `(reviewId, userId)` | The database, not the app, guarantees one vote |
| Stale averages | Hyperbolic time decay $w = 1/(1+\Delta t/30)$ plus a 180-day "current" rating | A review from 6 months ago weighs ~0.14 of one from yesterday |
| Long reviews nobody reads | Gemini summary into 5 fixed categories | Teaching, grading, approachability, workload, overall |

---

## 3. Contractual (claim) completeness and consistency: how well defined

The claim is stated formally in the submission file. In short: a review is
accepted **iff** the author is a verified student, the teacher taught that
student's batch that course, and the author has not reviewed that course in
the last 21 days; at most one vote per user per review; no non-admin response
reveals the reviewer; the rating is the time-decayed weighted mean.

**Completeness check: each clause maps to code and a test.**

| Clause | Enforced in | Tested by |
| :--- | :--- | :--- |
| Verified `@thapar.edu` account | `auth-service` OTP flow, `roleDetector.js` | `test-roles.js`, `test-e2e.js` |
| Teacher taught the student's batch | `courses/check-eligibility`, `eligible-teachers` | `test_cohorts.js` |
| One review per course per 21 days | `prisma.$transaction` in review service | `test-concurrency.js` Test 1 |
| One vote per user per review | `@@unique([reviewId, userId])` | `test-concurrency.js` Tests 2–3 |
| Reviewer anonymous to peers | Feedback service trusts only gateway-verified identity; responses strip author fields | 16 Oct adversarial audit, re-checked after fixes |
| Time-decayed rating | `calculateRating()` | Formula in `docs/atomic-transactions.md` |

**Consistency: where the contract changed, and how we resolved it.**

- *Identity vs anonymity.* The proposal promised "transparent identity"
  (name and roll number on each review). We judged that students would not
  write honest reviews of the teachers who grade them under their own names,
  so we redefined the contract to **verified but anonymous**: identity is known to the system
  (for cooldown and eligibility) but hidden from peers. The old wording was
  replaced in the code; the audit then checked that the new promise holds.
- *Cooldown scope.* First defined per teacher; a student taking two courses
  from the same teacher could only review one. Changed on 7 Sep to per
  (teacher, course).
- *AI fallback.* An early version returned a canned positive summary when
  Gemini failed. This contradicted "summaries come from student reviews", so
  it now returns *summary unavailable* instead.

---

## 4. Span and fitness of evaluation criteria

| Criterion | Measures | Fit for the claim | Status |
| :--- | :--- | :--- | :--- |
| Duplicate reviews under concurrency | rows in DB after 5 parallel submits | Direct test of the cooldown clause | 1 of 5 accepted: pass |
| Vote integrity | 20 parallel voters, 4 duplicate clicks | Direct test of idempotency | 20/20 and 1/4: pass |
| Eligibility | review attempts outside own batch | Direct test of the offering clause | Rejected: pass |
| Data coverage | faculty and offerings ingested | Without data, eligibility is meaningless | 832 / 2,937 |
| Anonymity and auth | adversarial white-box audit | Tries to *break* the claim, reducing self-bias | All critical findings fixed |
| Availability | HTTP checks; deploy health check | Needed for anything to be usable | Up on 28 Nov 2026 |
| Gateway latency < 100 ms | proposal target | Performance, not correctness | **Not yet measured** |
| Review quality / user satisfaction | user study | Whether the platform actually helps | **Not yet done** |

**Span.** The criteria cover correctness (concurrency, eligibility),
security and privacy (audit), data (coverage) and operations (availability).
They do not yet cover performance or human outcomes; those are the last two
rows and are listed as gaps rather than claimed.

**Fitness and bias.** Each test asserts a fixed number against the database,
so the result does not depend on our judgement. The audit was framed to find
failures; on its first pass it graded security **F** and we reported that
rather than hide it.

---

## 5. Principles of SE in implementation

**Architecture.**

```text
Browser (React 19 + Vite, on Vercel)
        │  /api/*  rewrites over HTTPS to api.rateprof.tech
        ▼
Caddy (TLS, Let's Encrypt)  only public entry; gateway listens on localhost
        ▼
API Gateway  (Express, :8000)  verifies Clerk/JWT, rate limits, helmet
        │  adds signed internal header
   ┌────┴─────────────────────┐
   ▼                          ▼
auth-service (:6001)      feedback-microservice (:6002)
users, profiles,          reviews, votes, replies, flags,
courses, support,         ratings, tags, Gemini summary
admin
   └────────────┬─────────────┘
                ▼
       PostgreSQL (Neon) via Prisma
```

| Principle | Where it is applied | Where we fall short (honest) |
| :--- | :--- | :--- |
| **Cohesion** | Each service owns one area: identity/catalogue vs feedback. Inside a service: routes → controllers → services → Prisma | Some React pages are very large (one component over 2,000 lines) |
| **Coupling** | Services talk only over HTTP through the gateway; the frontend knows only the gateway | Both services share one database, and two Prisma schemas describe it, so schema changes must be made twice |
| **DRY** | Shared secret check in `lib/secrets.js`; batch list in one `batches.js`; one rating function | Auth checks were duplicated across services (flagged in the audit); identity now comes from the gateway, but some copies remain |
| **SOLID: single responsibility** | Controllers parse HTTP, services hold business rules, Prisma holds data | |
| **SOLID: open/closed** | New review categories, tags and batches are data (DB rows / config), not code changes | |
| **SOLID: dependency inversion** | AI provider behind `aiService.js`; returning `null` is the contract, so the UI does not care which model or whether it is on | |
| **Integration** | One `npm run dev` / `make dev` runs all four parts; GitHub Actions deploys the backend on push; Vercel builds the frontend | No automated tests run before deploy yet |
| **Security** | OTP via `crypto.randomInt`; secrets only in GitHub Actions secrets, services refuse to start without them; gateway is the only trusted source of identity; rate limits on login, OTP and review submission; `helmet` headers; admins from an allow-list, not from the email string | Per-IP limits trust `X-Forwarded-For`, which a direct caller of `api.rateprof.tech` can fake; load shedding still caps total load |
| **Data integrity** | Transactions for check-then-insert; unique constraints; cascade deletes | |

---

## 6. How often revisited / redefined

The project has **118 commits over 23 distinct working days**, from
15 Aug to 30 Oct 2026 (Aug: 32, Sep: 65, Oct: 21).

| Date | What was revisited | Why |
| :--- | :--- | :--- |
| 15–18 Aug | Microservice split, DB design, README | Initial build for proposal and progress review |
| 1–2 Sep | Backend moved from Render to AWS EC2; CI deploy added | Render free-tier cold starts made the first request very slow |
| 4 Sep | Clerk added for sessions; Vercel build fixed | Session tokens expired and broke onboarding |
| 7 Sep | **Redefined:** replies anonymised; cooldown scoped per course | Privacy feedback; fairness for multi-course teachers |
| 8 Sep | Rebrand to RateProf, custom domain; full timetable ingestion | Move from demo data to real university data |
| 9–10 Sep | Admin dashboard batch API (832 calls → 1); semester rollover; CR corrections | Admin page froze; data needed upkeep |
| 13–16 Oct | **Redefined:** adversarial audit, then security fixes across all services | Audit found account takeover and de-anonymisation paths |
| 15–19 Oct | Electives, password recovery, 1k-user concurrency scaling, more branches | More batches and branches onboarded |
| 30 Oct | Lighter first load, PWA updates, anonymous support posts fixed | Mobile users and a second privacy leak |

The weekly journals in `journals/` record the same history per member.

---

## 7. Deployment and availability

**Hosting, stated clearly.**

| Part | Host |
| :--- | :--- |
| Frontend (React build) | **Vercel**, custom domain `rateprof.tech` (backup: `campus-feedback-system.vercel.app`) |
| API gateway + 2 microservices | **AWS EC2**, kept running by **PM2**, behind **Caddy** for HTTPS at `api.rateprof.tech` |
| Database | **Neon** serverless PostgreSQL |
| Docs | GitHub Pages (MkDocs) |

**How it stays up.**

1. The frontend is static files on Vercel's CDN, so it has no server to crash.
2. On EC2, PM2 restarts any service that crashes; `pm2 save` stores the
   process list so it is restored after a reboot.
3. Every push to `main` runs the GitHub Actions deploy. It writes secrets from
   GitHub, installs, regenerates Prisma and restarts the services, then **fails
   the job if any service is not online**, so a broken deploy is visible
   immediately instead of silently serving old code.
4. We moved off Render's free tier specifically because idle services slept
   and were slow to wake.
5. The UI handles a missing AI summary without breaking the page.

**Kill switch for the expensive operation (GenAI).** Gemini is the only paid
API. Removing `GEMINI_API_KEY` from the server environment (GitHub secret,
then redeploy) turns it off: the service returns `null`, the page shows
"summary unavailable", and everything else works. Summaries are cached in
memory so repeat views do not call the API.

**Before the presentation.** Set `GEMINI_API_KEY` back, redeploy, open
<https://www.rateprof.tech>, sign in, open a teacher with reviews and confirm
the AI summary loads; check `pm2 status` shows all three services online.

---

## 8. Conclusion

RateProf is live and its core rules (verified, eligible, one review per
course per 21 days, one vote per user) hold under concurrent load. The
biggest lesson came from testing our own claim adversarially: the first audit
failed us on security, and fixing it changed how the services trust each
other. Since then, the API is served only over HTTPS (Caddy with a Let's
Encrypt certificate) and the gateway no longer accepts direct connections.
Open work: one owner for the database schema, tests in CI before deploy, latency measurement, and a user
study with our batch.
