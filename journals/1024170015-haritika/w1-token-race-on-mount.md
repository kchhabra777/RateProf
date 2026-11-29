# Week 1 : First API Calls Go Out without a Session Token

# Token Race on Page Load

## Error:

Right after signing in with Clerk, the dashboard's first
requests sometimes failed, then worked after a refresh.
The failing calls came back with:

> 401 {"error":"Access denied. Authentication token is missing."}

## Relevant Context

The API client adds the session token to every request.
React registers a `tokenProvider` that asks Clerk for a
fresh token, but only after the auth context has mounted:

``` javascript
async function getHeaders(extraHeaders = {}) {
  let token = localStorage.getItem("campus_token");
  if (tokenProvider) {
    const dynamicToken = await tokenProvider();
    if (dynamicToken) token = dynamicToken;
  }
  /* ... */
}
```

## Key Observation

Components on the first screen fetched data in their own
effects, which can run *before* the auth context's effect
registers `tokenProvider`. For a new Clerk user there was
no `campus_token` in storage either, so the request went
out with no token at all.

## Solution

If the provider is not registered yet, ask Clerk directly,
since Clerk's session is already available on `window`:

``` javascript
  } else if (window.Clerk && window.Clerk.session) {
    try {
      const clerkToken = await window.Clerk.session.getToken();
      if (clerkToken) token = clerkToken;
    } catch (e) {}
  }
```

**Because**

React does not guarantee the order of effects across
different components. Code that needs the session must
not depend on another component having mounted first; a
direct fallback to the source of truth removes the race.
