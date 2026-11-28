# Work Journal: Haritika

**Student Name**: Haritika  
**Roll Number**: `1024170015`  
**Group / Batch**: 3Q1A / Team TechNova  
**Course Code & Title**: UCS503 - Software Engineering Project (2026-27 ODD)  
**Assigned Subsystem**: Frontend UI/UX Engineering, Review Flow Architecture, Verified Student Attribution & Two-Way Faculty Pedagogical Dialogue

---

## 📌 Executive Summary of Student Contributions

As the designated frontend engineer for **Team TechNova**, my primary responsibility was architecting and delivering the user-facing web client ([campus-feedback-system.vercel.app](https://campus-feedback-system.vercel.app)) for the Campus Feedback System. Using React 19, Vite, and custom CSS design tokens aligned with Thapar Institute's crimson and gold branding, I designed and implemented:

1. **Student & Faculty Onboarding Systems**: Multi-step registration capturing academic batch (`3Q11`–`3Q15`), branch, roll numbers, and teaching course offerings.
2. **Transparent Student Attribution**: Replacing untraceable, toxic reviews with verified identity badges (`👤 Haritika (1024170015) · haritika_be24@thapar.edu`).
3. **Atomic 21-Day Cooldown Interface**: Reactive feedback modal warning indicators and disabled submit states preventing review bombing.
4. **Interactive Star Rating & Real-time Scoring**: Accessible 1–5 star rating widgets with immediate numerical and qualitative level indicators.
5. **Two-Way Faculty Pedagogical Dialogue**: Dedicated response threads beneath course reviews allowing instructors to clarify pacing, assignments, and seek constructive suggestions.
6. **Self-Voting Mitigation & Clerk Theme Integration**: Seamless embedding of third-party Clerk authentication widgets with strict domain validation and client-side self-vote lockout.

---

## 📑 Weekly Work Logs Index

| Week | Date Range | Primary Focus / Milestone | Document Link |
| :---: | :---: | :--- | :---: |
| **Week 1** | 28 Jul 2026 – 03 Aug 2026 | Responsive UI Foundation, TIET Brand Identity & Multi-Step Role Onboarding | [w1-ui-onboarding.md](w1-ui-onboarding.md) |
| **Week 2** | 04 Aug 2026 – 10 Aug 2026 | Review Submission Modal, Interactive Star Ratings & 21-Day Anti-Spam Badge | [w2-review-modal.md](w2-review-modal.md) |
| **Week 3** | 11 Aug 2026 – 17 Aug 2026 | Two-Way Constructive Faculty Dialogue, Discussion Threads & Verified Role Badging | [w3-faculty-dialogue.md](w3-faculty-dialogue.md) |
| **Week 4** | 18 Aug 2026 – 24 Aug 2026 | Clerk Branded Authentication Embedding, Self-Voting Prevention & Course CRUD UI | [w4-third-party-authn-clerk.md](w4-third-party-authn-clerk.md) |

---

## 💻 Repository Code Artifacts Maintained
- `frontend/src/pages/StudentDashboard.jsx` — 2-column split-layout student stream and course filter.
- `frontend/src/pages/TeacherDashboard.jsx` — Faculty profile analytics, course offering cards, and review reply stream.
- `frontend/src/pages/StudentOnboarding.jsx` — Batch and roll number extraction workflow.
- `frontend/src/pages/TeacherOnboarding.jsx` — Department and course selection workflow.
- `frontend/src/components/WriteReviewModal.jsx` — Modal dialog with 21-day cooldown transparency warning.
- `frontend/src/components/ReviewCard.jsx` — Verified attribution card, voting buttons, and faculty reply view.
- `frontend/src/components/StarRating.jsx` — Reusable interactive rating component.
- `frontend/src/components/Navbar.jsx` — Official TIET crest header, user role indicator, and session management.
