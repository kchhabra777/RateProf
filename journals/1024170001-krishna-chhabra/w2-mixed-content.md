# Week 2 : Mixed Content after Moving the API to EC2

# Mixed Content

## Error:

After moving the backend from Render to an AWS EC2
instance, every API call from the live site failed in the
browser console:

> Mixed Content: The page at 'https://www.rateprof.tech/'
> was loaded over HTTPS, but requested an insecure
> resource 'http://3.82.17.79:8000/api/...'. This request
> has been blocked; the content must be served over HTTPS.

## Relevant Context

The frontend is served by Vercel over HTTPS. The EC2
gateway only listened on plain HTTP, and the frontend
called it directly through `VITE_API_BASE_URL`:

``` shell
VITE_API_BASE_URL=http://3.82.17.79:8000
```

## Key Observation

Browsers block any `http://` request made from an
`https://` page. The backend worked (it answered `curl`),
so the problem was where the browser sent requests, not
the server.

## Solution

Call the API on the same origin (`/api/...`) and let Vercel
forward it to EC2 with rewrites in `vercel.json`:

``` json
{
  "source": "/api/:match*",
  "destination": "http://3.82.17.79:8000/api/:match*"
}
```

**Because**

The browser now only talks to `https://www.rateprof.tech`,
so there is no insecure request to block; Vercel makes the
onward call server-side. This fixed the outage, but left
the Vercel-to-EC2 hop unencrypted. That hop was closed
later with HTTPS on `api.rateprof.tech` (Week 6).
