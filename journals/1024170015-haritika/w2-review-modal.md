# Week 2: Review Form Modal, Interactive Star Ratings & 21-Day Anti-Spam UI

**Student Name**: Haritika  
**Roll Number**: `1024170015`  
**Group / Batch**: 3Q1A / Team TechNova  
**Date Range**: 04 August 2026 – 10 August 2026  
**Assigned Role**: Frontend UI/UX Engineering  

---

## 🎯 Weekly Objectives
- Implement an interactive review submission modal (`WriteReviewModal.jsx`) connected to the feedback microservice.
- Build an accessible 1–5 star rating component (`StarRating.jsx`) featuring hover state previews.
- Design the transparent student attribution badge (`👤 Haritika (1024170015) · haritika_be24@thapar.edu`).
- Display clear visual warnings and cooldown timers informing students of the 21-day rate limit per faculty member.

---

## 🛠️ Key Implementation Details

### 1. Interactive Star Rating Component (`StarRating.jsx`)
- Built a reusable component utilizing Lucide SVG star icons with interactive states:
  - Supports hover effects allowing users to preview selected scores before clicking.
  - Dynamically renders score tooltips: 1 Star ("Needs Improvement"), 3 Stars ("Good"), 5 Stars ("Exceptional").
  - Accessible keyboard navigation (`Tab` and `Space`/`Enter` keys).

### 2. Review Submission Modal (`WriteReviewModal.jsx`)
- Engineered a modal dialog with full accessibility and focus-trapping:
  - Dynamically fetches and populates the selected faculty member's active course offerings from the API.
  - Textarea with live character counter (minimum 20 characters required to encourage meaningful, constructive qualitative feedback).
  - Prominent transparency notice alert:
    > *"Your review will be permanently attributed to: Haritika (1024170015). Anonymous reviews are prohibited to maintain academic integrity."*
  - Error banner integration displaying HTTP 429 cooldown errors if submitted before the 21-day window expires.

### 3. Review Card with Verified Attribution (`ReviewCard.jsx`)
- Implemented the card component rendering individual student reviews:
  - Shows verified student badge with branch and batch group tag.
  - Displays formatted date and relative timestamp (e.g., *"3 days ago"*).
  - Displays numerical score alongside filled star icons.
  - Integrated community moderation controls (Upvote and Downvote buttons with real-time count badges).

---

## 🧪 Testing & Verification
- **Form State Validation**: Verified that the submit button remains disabled until both a course is selected and a minimum 20-character review comment is provided.
- **Cooldown Error Handling**: Manually triggered repeated submissions on the same instructor to verify that the UI gracefully catches HTTP 429 status codes and displays a readable cooldown message rather than crashing.
- **Mobile Viewport Test**: Verified modal centering and touch-target responsiveness on Android and iOS screen sizes.

---

## ⚠️ Challenges & Resolutions
- **Challenge**: The review modal suffered from background scrolling issues on mobile devices when open.
- **Resolution**: Added a `useEffect` hook in `WriteReviewModal.jsx` locking `document.body.style.overflow = 'hidden'` on mount and restoring `'unset'` on unmount.

---

## ⏭️ Next Week's Plan
- Design and build the threaded faculty dialogue interface.
- Implement faculty response input boxes on the instructor dashboard.
- Add verified faculty title badges with gold-accented styling.
