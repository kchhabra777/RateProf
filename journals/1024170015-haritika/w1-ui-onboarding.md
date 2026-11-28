# Week 1: Frontend UI Architecture, Thapar Branding & Role Onboarding

**Student Name**: Haritika  
**Roll Number**: `1024170015`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 28 July 2026 – 03 August 2026  
**Assigned Role**: Frontend UI/UX Engineering  

---

## 🎯 Weekly Objectives
- Scaffold the single-page application client using React 19 and Vite.
- Establish the visual design system and CSS tokens incorporating official Thapar Institute crimson (`#b91c1c`), deep amber (`#d97706`), and slate typography.
- Design and implement multi-step onboarding interfaces (`StudentOnboarding.jsx` and `TeacherOnboarding.jsx`) to capture profile parameters.
- Build the global responsive navigation header (`Navbar.jsx`) featuring institutional crest branding.

---

## 🛠️ Key Implementation Details

### 1. Project Scaffolding & Responsive Layout System
- Configured React 19 single-page application setup via Vite with fast-refresh enabled.
- Implemented responsive CSS layout tokens in `frontend/src/index.css` supporting desktop, tablet, and mobile breakpoints.
- Created `Navbar.jsx` containing:
  - Official high-resolution TIET emblem (`tiet-logo-full.png`) and favicon.
  - Active session role badge (`STUDENT` or `TEACHER`) with user email display.
  - Quick action buttons (Logout, Write Review, Dashboard toggle).

### 2. Multi-Step Student Onboarding (`StudentOnboarding.jsx`)
- Built an onboarding questionnaire for newly registered `@thapar.edu` student accounts:
  - Validates and parses 10-digit roll number (e.g., `1024170015`).
  - Dropdown selector for academic engineering branches (CSE, COE, ECE, ENC, etc.).
  - Batch group selector (`3Q11` through `3Q15`) to enable dynamic faculty matching.
  - Year of study indicator with automatic profile generation upon form submission.

### 3. Faculty Onboarding Interface (`TeacherOnboarding.jsx`)
- Created faculty profile registration capturing:
  - Department (Computer Science and Engineering, Electrical, etc.).
  - Academic Designation (Professor, Associate Professor, Assistant Professor).
  - Dynamic course selection allowing instructors to associate with multiple course codes (e.g., `UCS503`, `UCS310`).

---

## 🧪 Testing & Verification
- **Cross-Browser Verification**: Verified rendering consistency on Chromium (Chrome/Edge) and Firefox.
- **Form Validation Testing**: Ensured empty roll numbers or invalid batch selections trigger client-side validation errors before dispatching API requests.
- **Responsive Layout**: Inspected layout using Chrome DevTools across viewport sizes (375px mobile, 768px tablet, 1440px desktop).

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Initial Vite production builds broke during deployment on Vercel due to path resolution errors for static TIET logo assets.
- **Resolution**: Relocated image assets into the `public/` directory and referenced them using absolute root paths in `Navbar.jsx`.

---

## ⏭️ Next Week's Plan
- Design the modal dialog for submitting course feedback.
- Build the interactive 1–5 star rating picker with qualitative descriptions.
- Implement the 21-day atomic cooldown warning badge on the student review view.
