# Week 3: Course Offerings & Dynamic Eligibility Matching Engine

**Student Name**: Robin Singla  
**Roll Number**: `1024170017`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 11 August 2026 – 17 August 2026  
**Assigned Role**: Student Authentication, Security & Eligibility Engine  

---

## 🎯 Weekly Objectives
- Design the course offering relational models linking instructors to academic courses, branches, and batches.
- Implement an eligibility matching engine restricting student evaluations to courses they were actually taught.
- Support wildcard (`ALL`) and sub-batch list matching for flexible academic schedules.
- Expose dual faculty directory queries ("Eligible Teachers" vs "All Faculty").

---

## 🛠️ Key Implementation Details

### 1. Course Offering Relational Schema (`CourseOffering`)
- Structured the `CourseOffering` model in Prisma with fields:
  - `teacherId`: Foreign key to `TeacherProfile`.
  - `courseCode`: Course catalogue code (e.g., `UCS503`, `UCS310`).
  - `courseName`: Descriptive course title.
  - `branchTaught`: Target engineering branch (e.g., `COE`, `CSE`, `ENC`, or `ALL`).
  - `batchTaught`: Comma-separated list or wildcard for student sub-batches (e.g., `3Q11,3Q12,3Q13` or `3Q1A`).
  - `academicYear`: Formatted academic session (e.g., `2026-27`).
  - `semester`: Term indicator (`ODD` or `EVEN`).

### 2. Student Eligibility Resolution Algorithm (`courseService.js`)
- Developed the eligibility check verifying whether a student is authorized to review a given faculty member:
  1. Extracts student's enrolled `branch` and `batch` (e.g., `CSE`, `3Q11`) from `StudentProfile`.
  2. Queries active `CourseOffering` records for the target instructor.
  3. Evaluates branch compatibility: matches if `branchTaught === 'ALL'` or includes student branch.
  4. Evaluates batch compatibility: matches if `batchTaught === 'ALL'` or contains student sub-batch string.
- If no matching offering exists, review creation is rejected with HTTP 403 Forbidden ("You are not enrolled in any course taught by this instructor").

### 3. Dual Directory Query Endpoints
- `GET /api/teachers`: Returns the complete campus directory with aggregated ratings.
- `GET /api/teachers/eligible`: Returns a personalized list of instructors who actively teach the calling student's batch.

---

## 🧪 Testing & Verification
- **Eligibility Boundary Testing**: Created test offerings for `UCS503` targeting `3Q11–3Q15`; verified that students in `3Q11` can review the teacher while students in `2A1` receive HTTP 403 Forbidden.
- **Wildcard Verification**: Verified that offerings configured with `branchTaught: 'ALL'` allow evaluations from all departmental cohorts.
- **Endpoint Load Testing**: Verified database query response times for `/api/teachers/eligible` averaged under 35ms.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Some faculty members teach combined laboratory batches (e.g. `3Q11+3Q12`), causing exact string matching to fail.
- **Resolution**: Implemented tokenized splitting on commas and plus symbols (`batchTaught.split(/[,+]/)`), trimming whitespace before comparison.

---

## ⏭️ Next Week's Plan
- Integrate third-party Clerk authentication synchronization.
- Harden faculty course offering CRUD endpoints (Edit & Delete).
- Build the report/flag moderation pipeline for student reviews.
