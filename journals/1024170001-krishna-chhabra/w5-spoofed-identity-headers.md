# Week 5 : Services Trusted Identity Headers Sent by Clients

# Header Spoofing

## Error:

A security review before launch found that a request could
pretend to be any user. Sending this header directly was
enough for a downstream service to treat the caller as
that user:

``` shell
curl -X POST https://www.rateprof.tech/api/reviews \
     -H "x-user-id: <someone-else's-id>" ...
```

## Relevant Context

After adding Clerk, the gateway verified the session token
and passed the identity to the services as headers:

``` javascript
proxyReq.setHeader("x-user-id", req.headers["x-user-id"]);
```

But headers with the same names sent by the client were
forwarded too, and the services had no way to tell who had
set them.

## Key Observation

The gateway verified tokens correctly. The flaw was that
the services trusted *any* `x-user-*` header, not only the
ones the gateway created.

## Solution

1. The gateway deletes client-sent identity headers before
   verifying the token, and only sets them after
   verification succeeds.
2. Every proxied request carries a shared secret, and the
   services reject requests without it (compared in
   constant time):

``` javascript
proxyReq.setHeader("x-gateway-secret", GATEWAY_INTERNAL_SECRET);
```

``` javascript
return Boolean(provided) && safeEqual(provided, requireEnv("GATEWAY_INTERNAL_SECRET"));
```

3. Services refuse to start if the secret is missing.

**Because**

Identity must come from one verified place. Anything the
client can type, including headers, is input, not proof.
The services now trust only what the gateway signed off on.
