# Week 4 : Admin Dashboard Freezes on 832 Rating Calls

# N+1 Requests

## Error:

After importing the full university timetable (832
faculty), the admin dashboard froze for a long time on
load, and the browser network tab filled with requests
like:

> GET /api/ratings/<teacherUserId>   (832 times)

## Relevant Context

The dashboard listed every teacher and then fetched each
teacher's rating one by one:

``` javascript
for (const t of teachers) {
  const r = await api.getTeacherRatings(t.userId);
  /* ... */
}
```

With a handful of seed teachers this was invisible.

## Key Observation

The cost grew with the number of teachers: one request
per row, each a full round trip from the browser through
Vercel, the gateway and the database (the "N+1" pattern).

## Solution

One endpoint that returns all ratings in a single query,
cached on the server, plus pagination in the table:

``` javascript
export const getAllRatingsSummary = async (req, res) => {
  const cached = ratingCache.get("__all_summary__");
  if (cached && Date.now() - cached.timestamp < RATING_CACHE_TTL) {
    return res.status(200).json(cached.data);
  }
  const ratings = await prisma.profileRating.findMany();
  /* build { ratings: { [userId]: {...} } } and cache it */
};
```

``` text
GET /api/ratings/batch/summary   (1 time)
```

**Because**

832 sequential calls became one call, and repeat views
are served from memory. Data that grows with real usage
should be fetched in bulk, and the code should be tested
with real-size data, not just the seed rows.
