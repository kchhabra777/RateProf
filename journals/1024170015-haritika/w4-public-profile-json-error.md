# Week 4 : Shared Teacher Profile Links Show a JSON Error

# Wrong API Paths

## Error:

Every "Share profile" link opened a page that showed:

> Unexpected token '<', "<!doctype "... is not valid JSON

## Relevant Context

The public teacher profile page fetched its data with
hand-written URLs:

``` javascript
fetch(`/api/profile/teachers/${encodeURIComponent(teacherId)}`)
fetch(`/api/feedback/reviews/${encodeURIComponent(t.userId || t.id)}`)
fetch(`/api/feedback/ratings/${encodeURIComponent(t.userId || t.id)}`)
```

The real routes are `/api/profiles/teachers/:id`,
`/api/reviews/reviewee/:id` and `/api/ratings/:userId`.
On Vercel, any path that is not a file or a known rewrite
falls through to the single-page app:

``` json
{ "source": "/(.*)", "destination": "/index.html" }
```

## Key Observation

The `<` in the error is the first character of
`index.html`. The wrong paths did not return 404; they
returned the app's HTML page with status 200, and
`response.json()` failed on it. So the message pointed at
JSON, while the real bug was the URL.

## Solution

Use the shared API client, which already has the correct
paths and adds the session token, instead of raw `fetch`:

``` javascript
const teacherData = await api.getTeacherProfile(encodeURIComponent(teacherId));
const [reviews, ratings] = await Promise.all([
  api.getTeacherReviews(revieweeId, 1),
  api.getTeacherRatings(revieweeId)
]);
```

**Because**

One place for API paths means one place to get them right.
"Unexpected token '<'" almost always means the server sent
an HTML page where JSON was expected; check the URL and the
response body before the parsing code.
