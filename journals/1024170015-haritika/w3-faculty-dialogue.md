# Week 3: Two-Way Faculty Dialogue & Constructive Reply Systems

**Student Name**: Haritika  
**Roll Number**: `1024170015`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 11 August 2026 – 17 August 2026  
**Assigned Role**: Frontend UI/UX Engineering  

---

## 🎯 Weekly Objectives
- Transform the traditionally one-way feedback channel into a two-way constructive pedagogical dialogue.
- Build the faculty reply input form on `TeacherDashboard.jsx` allowing instructors to reply directly to reviews.
- Design verified faculty badges with gold/crimson styling to distinguish instructor responses from student comments.
- Implement threaded reply views beneath each review card in `ReviewCard.jsx`.

---

## 🛠️ Key Implementation Details

### 1. Two-Way Pedagogical Dialogue Architecture
- Traditional course feedback systems offer zero channels for instructors to respond to constructive criticism. To resolve this, I implemented an interactive discussion thread directly attached to each student evaluation.
- When an instructor logs in, the system verifies whether the current profile ID matches the `teacherId` of the review.

### 2. Faculty Reply Form Component
- Embedded inside `TeacherDashboard.jsx` and `ReviewCard.jsx`:
  - Features an intuitive input placeholder:
    > *"Reply to student (e.g. ask how you can improve lectures, clarify course pacing, or address laboratory issues)..."*
  - Includes a prominent action button: `"Reply as Faculty"`.
  - Implements optimistic UI updates so submitted replies render immediately in the thread without waiting for a full page reload.

### 3. Verified Faculty Attribution Badge
- Designed distinct styling for instructor responses:
  - Gold border accentuation (`border-amber-400/50`) and soft background tinting.
  - Verified role badge: `👨‍🏫 Dr. Raghav B. Venkataramaiyer [Professor (CSED)]`.
  - Timestamp indicator showing when the pedagogical clarification was posted.

### 4. Interactive Review Filtering on Student Dashboard
- Implemented course-specific filtering dropdown in `StudentDashboard.jsx` allowing students to filter faculty cards and reviews by course code (e.g., `UCS503`, `UCS310`, or `ALL`).

---

## 🧪 Testing & Verification
- **Role Isolation Testing**: Confirmed that students cannot see or access the "Reply as Faculty" input box, preserving response integrity.
- **Optimistic UI Verification**: Verified that upon submitting a reply, the UI immediately appends the response to the review's reply array and increments the reply counter.
- **Threaded Layout Verification**: Verified indentation and visual hierarchy across deep discussion threads on mobile devices.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: Multiple replies on a single review card caused the card height to expand excessively, cluttering the student dashboard stream.
- **Resolution**: Implemented an expandable/collapsible toggle ("*Show X Replies*" / "*Hide Replies*") with smooth CSS height transitions.

---

## ⏭️ Next Week's Plan
- Integrate third-party authentication (Clerk) customized with Thapar University branding.
- Implement client-side disabled states to prevent self-voting on reviews and replies.
- Build interactive course offering management dialogs (Edit and Delete) in the faculty dashboard.
