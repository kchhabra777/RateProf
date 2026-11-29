# Week 2 : Clerk Users Rejected after Re-linking

# Stale Clerk ID

## Error:

After we moved sign-in to Clerk, some students who had an
older account were sent back to the login screen even
though Clerk said they were signed in. The fallback token
check kept failing for them.

## Relevant Context

When a Clerk user signs in, the auth service links them to
our own `User` row and stores the Clerk ID in
`passwordHash` as `CLERK_<clerkId>`. The update only ran
when the field did not already start with `CLERK_`:

``` javascript
} else if (clerkId && (!user.passwordHash ||
                       !user.passwordHash.startsWith("CLERK_"))) {
  // link the Clerk account
}
```

## Key Observation

A user who deleted and re-created their Clerk account (or
signed in with a different Clerk identity for the same
email) got a *new* Clerk ID. Their row still held the
*old* `CLERK_...` value, so the condition was false, the
link was never updated, and later lookups by Clerk ID found
nobody.

## Solution

Update whenever the stored value differs from the current
Clerk ID, not just when it is missing:

``` javascript
} else if (clerkId && user.passwordHash !== `CLERK_${clerkId}`) {
  // re-link to the current Clerk account
}
```

**Because**

An external identity can change while the person (and
their email) stays the same. Comparing against the exact
current value keeps our record in sync; checking only
"is something there?" let an outdated value pass.
