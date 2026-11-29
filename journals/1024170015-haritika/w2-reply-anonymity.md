# Week 2 : Student Names Visible on Review Replies

# Reply Anonymity

## Error:

Reviews were anonymous, but the discussion under them was
not. A student replying to a review appeared with their
full name, so classmates (and the teacher) could link a
student to the opinions in that thread.

## Relevant Context

Replies stored and returned whatever author name and badge
were attached when the reply was created:

``` javascript
await prisma.reviewReply.create({
  data: { /* ... */ authorName, authorBadge }
});
```

The reply thread component simply rendered `authorName`.

## Key Observation

Anonymity has to hold everywhere a student writes, not only
on the review form. Hiding names only in the UI would not
be enough either, because the names would still be in the
API response.

## Solution

Decide the displayed identity on the server, by role, both
when saving and when returning replies. Faculty and admins
stay named (their replies are meant to be official);
students become "Anonymous Student":

``` javascript
const isPrivileged = authorRole === "TEACHER" || authorRole === "ADMIN";
const sanitizedAuthorName = isPrivileged
  ? (authorName || (authorRole === "TEACHER" ? "Faculty Member" : "Administrator"))
  : "Anonymous Student";
const sanitizedAuthorBadge = isPrivileged
  ? (authorBadge || (authorRole === "TEACHER" ? "Faculty" : "Admin"))
  : "Verified Student";
```

**Because**

Privacy rules belong in the backend, where the client
cannot see or change them. The UI now shows a "Verified
Student" badge, which keeps trust (the person is a real
student) without revealing who they are.
