# Week 1 : Rapid Double Clicks Create Two Votes

# Vote Idempotency

## Error:

Clicking "Helpful" quickly several times could count more
than one vote from the same student. When we first added
the database guard, the extra clicks failed with:

> Unique constraint failed on the fields:
> (`reviewId`,`userId`)

## Relevant Context

The vote service looks for an existing vote and then
creates or toggles it:

``` javascript
const existingVote = await prisma.reviewVote.findUnique({
  where: { reviewId_userId: { reviewId, userId } }
});
if (existingVote && existingVote.voteType === voteType) {
  await prisma.reviewVote.delete({ /* ... */ });   // click again = undo
  return { deleted: true, voteType: null };
}
return prisma.reviewVote.create({ data: { reviewId, userId, voteType } });
```

## Key Observation

Two clicks a few milliseconds apart both run `findUnique`
before either runs `create`, so both see "no vote yet".
Checking in application code alone cannot stop this.

## Solution

Make the database the final judge with a composite unique
key in `schema.prisma`:

``` prisma
model ReviewVote {
  /* ... */
  @@unique([reviewId, userId])
}
```

The same rule is applied to reply votes
(`@@unique([replyId, userId])`), and a student cannot vote
on their own review:

``` javascript
if (review.reviewerId === userId) {
  throw new Error("You cannot vote on your own review.");
}
```

Concurrency test (4 parallel clicks from one student):

> Distinct Votes in DB:    1 (Expected: 1)

**Because**

A unique index is checked inside the database at the
moment of insert, so only one of the racing requests can
succeed no matter how fast they arrive. The error message
above is the guard working, and is now shown to the user
as a plain message instead of a database error.
