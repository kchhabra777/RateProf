# Week 4: Clerk Third-Party Auth Integration, Self-Voting Prevention & Course CRUD UI

**Student Name**: Haritika  
**Roll Number**: `1024170015`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 18 August 2026 – 24 August 2026  
**Assigned Role**: Frontend UI/UX Engineering  

---

## 🎯 Weekly Objectives
- Style and embed Clerk `<SignIn />` and `<SignUp />` third-party authentication components customized with official Thapar branding.
- Implement client-side disabled states on `ReviewCard.jsx` to prevent users from upvoting or downvoting their own reviews.
- Build interactive course management UI (Course Addition, Editing, and Deletion dialogs) in `TeacherDashboard.jsx`.
- Integrate non-institutional email warning banners to enforce strict university domain policy.

---

## 🛠️ Key Implementation Details

### 1. Clerk UI Branded Theme Integration (`AuthPage.jsx`)
- Embedded Clerk React components inside a custom authentication card matching Thapar University visual guidelines:
  - Custom crimson primary accents (`#b91c1c`) and subtle drop-shadow card styling.
  - Smooth tabbed toggle between "Sign In" and "Create Account".
  - Instant client-side validation rejecting non-`@thapar.edu` domains with an institutional prompt:
    > *"Access Restricted: Please sign in with your official @thapar.edu institutional credentials."*

### 2. Self-Voting Mitigation in Review Feed (`ReviewCard.jsx`)
- Implemented client-side guard checking current authenticated user against `review.studentId`:
  - When `isOwnReview === true`, the Upvote and Downvote buttons are rendered in a distinct disabled state with reduced opacity (`opacity: 0.5`).
  - Added an informative tooltip on hover: *"You cannot vote on your own review"*, preventing accidental or deliberate score manipulation.

### 3. Faculty Course Offering Management (`TeacherDashboard.jsx`)
- Designed and mounted interactive management controls for registered courses:
  - **Add Course Offering Modal**: Allows instructors to register course codes, academic year (`2026-27`), semester (`ODD`), and batch targets.
  - **Edit Dialog**: Inline modal to update course title, section, or lecture schedule.
  - **Delete Confirmation Dialog**: Modal with safety prompt preventing accidental deletion of courses with existing student reviews.

---

## 🧪 Testing & Verification
- **Self-Voting Guard Verification**: Logged in as a student reviewer and verified that vote buttons on own reviews cannot be clicked or triggered via keyboard shortcuts.
- **Clerk Flow Verification**: Tested user signup flow with valid `@thapar.edu` and confirmed that domain restriction alerts trigger immediately for `@gmail.com` addresses.
- **Course CRUD UI Verification**: Tested adding, editing, and deleting course offerings; verified that the dashboard view automatically refetches and renders updated cards.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Clerk's default iframe/component styles conflicted with the global CSS reset in Tailwind/Vite, causing misaligned inputs.
- **Resolution**: Utilized Clerk's `appearance` prop to pass custom class names and inline CSS variables matching our design tokens.

---

## ⏭️ Next Week's Plan
- Optimize bundle size using Vite build chunking and lazy-loading for dashboard views.
- Conduct final end-to-end user experience testing alongside API Gateway and backend microservices.
- Finalize documentation and deployment verification on Vercel.
