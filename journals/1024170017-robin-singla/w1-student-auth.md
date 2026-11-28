# Week 1: Student Authentication, Domain Security & Role Determination

**Student Name**: Robin Singla  
**Roll Number**: `1024170017`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 28 July 2026 – 03 August 2026  
**Assigned Role**: Student Authentication, Security & Eligibility Engine  

---

## 🎯 Weekly Objectives
- Enforce strict institutional university domain authentication (`@thapar.edu`).
- Implement cryptographic 6-digit One-Time Password (OTP) generation and email dispatch.
- Develop deterministic role detection logic preventing student/faculty privilege escalation.
- Structure database entities for OTP state persistence with automated expiration.

---

## 🛠️ Key Implementation Details

### 1. Deterministic Role Detection Algorithm (`roleDetector.js`)
- Higher education evaluations are prone to privilege manipulation if roles are submitted by clients. I engineered a server-side parser analyzing normalized email strings:
  - Validates university domain: strictly rejects non-`@thapar.edu` domains with HTTP 400.
  - Matches student batch tokens: checks local part against regex `/(?:^|_|\.)be(2[3-9]|30)(?:$|_|\.|\d*)/i`.
  - Automatically asserts role parameters:
    - If email contains `be24` (e.g., `rsingla_be24@thapar.edu`), sets `role: "STUDENT"`, `batch: "BE24"`.
    - If email lacks batch prefix (e.g., `bv.raghav@thapar.edu`), sets `role: "TEACHER"`.

### 2. Cryptographic OTP Verification Service (`emailOtpService.js`)
- Developed the OTP generation pipeline using Node.js `crypto.randomInt(100000, 999999)`:
  - Generates unpredictable 6-digit numeric codes.
  - Stores hashes in `OtpVerification` with a strict 10-minute time-to-live (`expiresAt`).
  - Implements verification routines invalidating OTPs after successful registration or upon expiry.
  - Created a developer test utility (`npm run otp`) enabling rapid local development against Neon PostgreSQL.

### 3. Authentication Routes & Middleware (`authController.js`)
- Implemented `/api/auth/check-email`, `/api/auth/request-otp`, `/api/auth/signup`, and `/api/auth/login`.
- Emits stateless JSON Web Tokens (JWT) signed with HMAC-SHA256 containing decoded user attributes.

---

## 🧪 Testing & Verification
- **Regex Edge Cases**: Tested variations including `john_be24@thapar.edu`, `jane.doe@thapar.edu`, `fake@gmail.com`, and malformed strings.
- **OTP Expiration Testing**: Verified that OTP verification requests submitted after 10 minutes return HTTP 400 ("OTP has expired").
- **Tamper Testing**: Attempted registering a student email while injecting `role: "TEACHER"` in the request payload; verified that the server overrides client input and enforces `STUDENT`.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Students using different email alias styles (e.g., underscores vs periods) occasionally failed batch extraction.
- **Resolution**: Refined the regex pattern to match both word boundaries and non-word separators (`_`, `.`, numbers) around `be23`–`be30`.

---

## ⏭️ Next Week's Plan
- Design the community voting engine for student reviews and faculty replies.
- Enforce idempotent voting using PostgreSQL composite unique keys.
- Implement vote toggle and switch logic (upvote to downvote).
