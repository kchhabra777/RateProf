# Week 6 : Caddy apt Key Unreadable during HTTPS Setup

# HTTPS for the API

## Error:

While adding HTTPS for the API (Caddy with a Let's Encrypt
certificate on `api.rateprof.tech`), the automated deploy
failed while installing Caddy:

> W: The key(s) in the keyring
> /usr/share/keyrings/caddy-stable-archive-keyring.gpg are
> ignored as the file is not readable by user executing
> gpgv.
> E: The repository
> 'https://dl.cloudsmith.io/public/caddy/stable/deb/debian
> any-version InRelease' is not signed.

## Relevant Context

`deploy-aws.sh` writes the services' `.env` files first,
and sets a strict file mask so secrets are private:

``` shell
umask 077
```

The Caddy install steps ran later in the same script and
saved the repository key with that mask (mode `600`).

## Key Observation

`apt` checks signatures as an unprivileged user, so it
could not read a key file only root could read. The key
was correct; its permissions were not.

## Solution

Run the HTTPS setup in its own function with a normal
mask, fix the key's permissions, and never let this
optional step fail the whole deploy:

``` shell
setup_https() {
  umask 022
  # ... install Caddy ...
  sudo -n chmod 644 /usr/share/keyrings/caddy-stable-archive-keyring.gpg \
                    /etc/apt/sources.list.d/caddy-stable.list
}
setup_https || echo "HTTPS setup hit an error; the API keeps running."
```

Then: DNS `A` record `api` → the EC2 address, port 443
opened in the security group, Vercel rewrites switched to
`https://api.rateprof.tech`, and the gateway bound to
`127.0.0.1` so HTTPS is the only way in.

**Because**

A file mask applies to every file the process creates
afterwards, not just the ones it was meant for. Secrets
need `077`; system files that other users must read need
`022`.
