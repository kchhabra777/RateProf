# Week 7 : Gemini Summary Request Hangs for over a Minute

# AI Summary Timeout

## Error:

Tests generated from our OpenAPI spec found that the AI
summary endpoint did not answer:

> GET /api/reviews/teachers/<id>/ai-summary
> curl: (28) Operation timed out after 60000 milliseconds

Later calls returned quickly, but always with:

``` json
{ "status": "unavailable", "summary": null }
```

## Relevant Context

The service called a single model with no time limit:

``` javascript
const response = await client.models.generateContent({
  model: 'gemini-3.5-flash', contents: prompt, /* ... */
});
```

Testing the models the API key could use showed:

``` text
gemini-3.5-flash        timeout after 20 s
gemini-3.5-flash-lite   valid summary in 1.7 s
gemini-3.8-flash        503 "high demand"
```

## Key Observation

The key was fine. The chosen model had stopped answering,
and with no timeout one hanging upstream call held the
request (and a gateway connection) open indefinitely.

## Solution

Try a list of models in order, cap each attempt, keep the
total under the gateway's 20 s proxy timeout, and ask for
low "thinking" so answers are fast:

``` javascript
const MODELS = (process.env.GEMINI_MODELS ||
  "gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.5-flash").split(",");
for (const model of MODELS) {
  // Promise.race(generateContent, 8 s timer); stop at a 16 s total budget
}
```

**Because**

An external API can be slow, overloaded or retired at any
time. Every call to one needs a timeout and a fallback, so
the page shows "unavailable" in seconds instead of hanging,
and the model list can change through configuration
without a code change.
