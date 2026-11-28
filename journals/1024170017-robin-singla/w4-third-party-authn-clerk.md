# Week 4: Clerk Third-Party Auth Synchronization & Course Management Hardening

**Student Name**: Robin Singla  
**Roll Number**: `1024170017`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 18 August 2026 – 24 August 2026  
**Assigned Role**: Student Authentication, Security & Eligibility Engine  

---

## 🎯 Weekly Objectives
- Synchronize third-party Clerk identity tokens with Neon PostgreSQL database entities.
- Implement faculty course offering management endpoints (Edit and Delete).
- Expand student sub-batch support across all university branches.
- Build the review flag moderation endpoint for reporting abusive content.

---

## 🛠️ Key Implementation Details

### 1. Clerk Identity Synchronization (`POST /api/auth/clerk-sync`)
- Built the backend synchronization pipeline linking verified Clerk user accounts to our PostgreSQL database:
  - Accepts authenticated Clerk payloads (`email`, `fullName`, `clerkId`).
  - Executes server-side role detection through `determineRoleFromEmail()` to prevent privilege escalation.
  - Automatically provisions or links existing `User`, `StudentProfile`, or `TeacherProfile` records using an upsert pattern.
  - Generates an internal API Gateway JWT token returning unified user session state.

### 2. Course Offering CRUD Endpoints (`courseController.js`)
- Developed and secured faculty course management routes:
  - `POST /api/courses/offerings`: Creates new course offering.
  - `PUT /api/courses/offerings/:id`: Updates course title, batch targets, or schedule.
  - `DELETE /api/courses/offerings/:id`: Removes a course offering with ownership validation ensuring instructors can only modify their own offerings.

### 3. Review Moderation & Flagging Pipeline
- Implemented `POST /api/reviews/:id/flag` and `GET /api/reviews/flags`:
  - Enables authenticated users to flag inappropriate or offensive reviews with a reason code (`OFFENSIVE`, `SPAM`, `INACCURATE`).
  - Enforces `@@unique([reviewId, userId])` on `ReviewFlag` to prevent duplicate reports by the same actor.

---

## 🧪 Testing & Verification
- **Clerk Webhook/Sync Verification**: Tested registration of new accounts with Clerk OAuth and confirmed that corresponding PostgreSQL rows were automatically created.
- **Ownership Verification**: Attempted updating Teacher A's course offering using Teacher B's JWT; verified that the server correctly returned HTTP 403 Forbidden.
- **Flag Test**: Tested review flagging flow and confirmed that flagged items surface on the moderation queue.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Clerk occasionally sent emails without full name metadata for OAuth users, resulting in null database fields.
- **Resolution**: Added fallback logic in `/api/auth/clerk-sync` defaulting `fullName` to the email username prefix when undefined.

---

## ⏭️ Next Week's Plan
- Optimize database indexes on `CourseOffering` and `ReviewVote` tables.
- Run comprehensive integration tests linking Gateway, Auth, and Feedback microservices.
- Finalize production deployment verification on Render and Neon Cloud.
