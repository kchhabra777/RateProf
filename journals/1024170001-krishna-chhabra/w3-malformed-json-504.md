# Week 3 : Malformed JSON Hangs the Auth Service (504)

# Requests That Never Answer

## Error:

Some sign-up and OTP requests never got a response. The
gateway eventually gave up and the browser showed a
`504 Gateway Timeout`.

## Relevant Context

Two separate things could leave a request open in
`auth-service`:

1. A request body that is not valid JSON makes
   `express.json()` throw a `SyntaxError`. The service had
   no error-handling middleware, so no JSON response was
   ever sent back through the gateway.
2. `nodemailer` had no timeouts, so a slow SMTP server
   kept the OTP request waiting indefinitely.

## Key Observation

A 504 means the gateway waited and nothing came back. In
both cases the service was not crashing; it simply never
finished the response.

## Solution

Add an error handler after the routes, and timeouts on the
mail transport:

``` javascript
app.use((err, req, res, next) => {
  if (err instanceof SyntaxError && err.status === 400 && "body" in err) {
    return res.status(400).json({ error: "Invalid JSON format in request body" });
  }
  res.status(err.status || 500).json({ error: "Internal server error" });
});
```

``` javascript
nodemailer.createTransport({
  /* host, port, auth ... */
  connectionTimeout: 5000,
  greetingTimeout: 5000,
  socketTimeout: 5000
});
```

**Because**

Every request must end in a response, even when the input
is broken or a dependency is slow. A fast `400` or a
time-boxed failure is far better than a hanging
connection that ties up the gateway.
