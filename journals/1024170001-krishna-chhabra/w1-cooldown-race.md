# Week 1 : Duplicate Reviews from Parallel Submissions

# 21-Day Cooldown Race

## Error:

A student could post several reviews for the same teacher
and course at once, although the rule is one review every
21 days. The concurrency test showed it directly:

> Total Parallel Requests: 5 simultaneous submissions
> Successful Submissions:  5 (Expected: 1)

## Relevant Context

The first version checked the cooldown and then inserted
the review as two separate database calls:

``` javascript
const lastReview = await prisma.review.findFirst({
  where: { reviewerId, revieweeId, courseCode,
           createdAt: { gte: cooldownThreshold } }
});
if (lastReview) throw new Error("21-day cooldown active.");
return prisma.review.create({ data: { /* ... */ } });
```

## Key Observation

All five requests ran `findFirst` before any of them ran
`create`, so every request saw "no recent review" and
went ahead. The check was correct; the gap between the
check and the insert was the bug (a check-then-act race).

## Solution

Run the check and the insert inside one transaction:

``` javascript
const review = await prisma.$transaction(async (tx) => {
  const lastReview = await tx.review.findFirst({ where: { /* same */ } });
  if (lastReview) throw new Error("21-day cooldown active.");
  return tx.review.create({ data: { /* ... */ } });
});
```

After the change (`make test`):

> Successful Submissions:  1 (Expected: 1)
> Blocked by Cooldown:     4 (Expected: 4)

**Because**

A transaction makes the read and the write one unit of
work, so no other request can slip a review in between.
Business rules of the form "check, then write" must live
in the database transaction, not in two separate calls,
and must be tested with parallel requests, not one at a
time.
