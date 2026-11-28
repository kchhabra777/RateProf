# Work Journal: Robin Singla

**Student Name**: Robin Singla  
**Roll Number**: `1024170017`  
**Group / Batch**: 3Q1A / Team TechNova  
**Course Code & Title**: UCS503 - Software Engineering Project (2026-27 ODD)  
**Assigned Subsystem**: Student Authentication, Role Determination, Voting Mechanisms, Idempotency & Course Eligibility Engine

---

## 📌 Executive Summary of Student Contributions

As a backend and authentication engineer for **Team TechNova**, my primary focus was designing and implementing the domain security, user role verification, and community voting mechanics for the Campus Feedback System. Working across `auth-service` and `feedback-microservice`, I built:

1. **Deterministic Role Detection Engine**: Implemented `determineRoleFromEmail.js` using regular expressions that parse incoming `@thapar.edu` email prefixes, automatically assigning `STUDENT` roles with academic batch identifiers (e.g., `BE24`) or `TEACHER` roles without manual administrator intervention.
2. **Cryptographic OTP Dispatch & Verification**: Built a multi-factor authentication mechanism generating 6-digit cryptographic OTPs with a 10-minute time-to-live (TTL), backed by database tracking in the `OtpVerification` table.
3. **Idempotent Community Voting Pipeline**: Enforced strict one-vote-per-user guarantees using composite primary/unique database constraints (`@@unique([reviewId, userId])` and `@@unique([replyId, userId])`), supporting atomic upvote/downvote toggles and un-vote actions.
4. **Course Offerings & Eligibility Matching**: Engineered the course enrollment filter allowing students to review only faculty members who actively teach their specific branch and batch subgroup (`3Q11`–`3Q15`).
5. **Clerk User Synchronization (`/api/auth/clerk-sync`)**: Automated synchronization linking third-party Clerk identity tokens to PostgreSQL database profiles while preserving institutional role assertions.

---

## 📑 Weekly Work Logs Index

| Week | Date Range | Primary Focus / Milestone | Document Link |
| :---: | :---: | :--- | :---: |
| **Week 1** | 28 Jul 2026 – 03 Aug 2026 | Strict Institutional Email Verification, Regex Role Lock & Cryptographic OTPs | [w1-student-auth.md](w1-student-auth.md) |
| **Week 2** | 04 Aug 2026 – 10 Aug 2026 | Review & Reply Voting Engine, Atomic Idempotency & Composite Unique Constraints | [w2-voting-idempotency.md](w2-voting-idempotency.md) |
| **Week 3** | 11 Aug 2026 – 17 Aug 2026 | Dynamic Course Offering Architecture & Branch/Sub-Batch Eligibility Matching | [w3-course-offerings.md](w3-course-offerings.md) |
| **Week 4** | 18 Aug 2026 – 24 Aug 2026 | Clerk Identity Database Sync, Course CRUD Hardening & Flag Moderation | [w4-third-party-authn-clerk.md](w4-third-party-authn-clerk.md) |

---

## 💻 Repository Code Artifacts Maintained
- `auth-service/src/utils/roleDetector.js` — Core regex parser assigning `STUDENT`/`TEACHER` roles.
- `auth-service/src/services/emailOtpService.js` — 6-digit cryptographic OTP generation & verification.
- `auth-service/src/controllers/authController.js` — Signup, login, email verification & Clerk sync handlers.
- `feedback-microservice/src/services/voteService.js` — Idempotent upvote, downvote, and toggle/un-vote logic.
- `feedback-microservice/src/controllers/courseController.js` — Course offering registration and batch eligibility mapping.
- `auth-service/prisma/schema.prisma` — Schema definitions for `User`, `OtpVerification`, and `CourseOffering`.
