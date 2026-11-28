# Week 2: Review Voting Engine, Idempotency & Composite Unique Constraints

**Student Name**: Robin Singla  
**Roll Number**: `1024170017`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 04 August 2026 – 10 August 2026  
**Assigned Role**: Student Authentication, Security & Eligibility Engine  

---

## 🎯 Weekly Objectives
- Implement an upvote/downvote system for student reviews and faculty replies.
- Enforce strict 1-vote-per-user guarantees at the relational database layer.
- Support atomic vote toggling (clicking UP twice removes the vote) and switching (from UP to DOWN).
- Expose RESTful voting endpoints on the feedback microservice.

---

## 🛠️ Key Implementation Details

### 1. Database-Level Idempotency Design
- To prevent vote inflation and race conditions, I established composite unique constraints in Prisma:
  - `ReviewVote`: `@@unique([reviewId, userId])`
  - `ReplyVote`: `@@unique([replyId, userId])`
- This ensures that even under parallel client requests, PostgreSQL rejects duplicate vote records at the storage engine level.

### 2. State-Machine Toggle & Switch Logic (`voteService.js`)
- Structured the voting routine to handle three distinct transition states:
  1. **New Vote**: Inserts a new `ReviewVote` record and increments the corresponding tally on `Review` (`upvotes` or `downvotes`).
  2. **Un-vote (Toggle)**: If an incoming vote matches the user's existing vote type, the vote record is deleted and the counter is decremented.
  3. **Switch Vote**: If a user switches from `UP` to `DOWN`, the existing record is updated, the previous counter is decremented, and the new counter is incremented within a unified `prisma.$transaction`.

### 3. API Route Definitions
- `POST /api/reviews/:id/vote`: Accepts `{ voteType: "UP" | "DOWN" }`.
- `POST /api/reviews/replies/:id/vote`: Accepts `{ voteType: "UP" | "DOWN" }`.
- Returns updated aggregate counts and the caller's active vote state (`userVote: "UP" | "DOWN" | null`).

---

## 🧪 Testing & Verification
- **Double-Click Idempotency Test**: Dispatched 10 rapid parallel vote requests with the same JWT; verified that the database maintains exactly 1 vote record without count drift.
- **Toggle Test**: Verified that upvoting an already upvoted review removes the vote and restores the counter to 0.
- **Switch Test**: Verified that changing an upvote to a downvote correctly shifts the tallies (-1 UP, +1 DOWN).

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Network retries or rapid clicking caused intermittent negative vote counts when concurrent transactions attempted decrements simultaneously.
- **Resolution**: Wrapped the count adjustments in `prisma.$transaction` and added SQL clamp guards (`Math.max(0, count)`) ensuring vote tallies never drop below zero.

---

## ⏭️ Next Week's Plan
- Build the course offerings database models and endpoints.
- Implement batch and branch eligibility matching for student reviews.
- Restrict review submissions so students can only review courses they actively attend.
