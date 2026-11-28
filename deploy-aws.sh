#!/bin/bash
set -euo pipefail

echo "🚀 Starting Campus Feedback System AWS Deployment..."

# Secrets come from the environment (GitHub Actions secrets passed over SSH), never from this file.
for var in DATABASE_URL JWT_SECRET GATEWAY_INTERNAL_SECRET CLERK_SECRET_KEY CLERK_PUBLISHABLE_KEY; do
  if [ -z "${!var:-}" ]; then
    echo "❌ Missing required environment variable: $var" >&2
    exit 1
  fi
done
GEMINI_API_KEY="${GEMINI_API_KEY:-}"
ADMIN_EMAILS="${ADMIN_EMAILS:-}"
SMTP_HOST="${SMTP_HOST:-}"
SMTP_PORT="${SMTP_PORT:-587}"
SMTP_USER="${SMTP_USER:-}"
SMTP_PASS="${SMTP_PASS:-}"
SMTP_FROM="${SMTP_FROM:-}"
# HTTPS front door for the API (Caddy + Let's Encrypt). Set API_DOMAIN="" to skip.
API_DOMAIN="${API_DOMAIN-api.rateprof.tech}"
# 127.0.0.1: the gateway only listens inside the server, so HTTPS through Caddy is the only way in.
# Set GATEWAY_HOST=0.0.0.0 to expose port 8000 again (e.g. if Caddy is removed).
GATEWAY_HOST="${GATEWAY_HOST:-127.0.0.1}"

# .env files readable by the deploy user only
umask 077

# 1. Write auth-service .env
echo "📦 Configuring auth-service .env..."
cat << ENVFILE > auth-service/.env
DATABASE_URL="${DATABASE_URL}"
PORT=6001
NODE_ENV=production
JWT_SECRET="${JWT_SECRET}"
GATEWAY_INTERNAL_SECRET="${GATEWAY_INTERNAL_SECRET}"
CLERK_SECRET_KEY="${CLERK_SECRET_KEY}"
ADMIN_EMAILS="${ADMIN_EMAILS}"
SMTP_HOST="${SMTP_HOST}"
SMTP_PORT=${SMTP_PORT}
SMTP_USER="${SMTP_USER}"
SMTP_PASS="${SMTP_PASS}"
SMTP_FROM="${SMTP_FROM}"
ENVFILE

# 2. Write feedback-microservice .env
echo "📦 Configuring feedback-microservice .env..."
cat << ENVFILE > feedback-microservice/.env
DATABASE_URL="${DATABASE_URL}"
PORT=6002
NODE_ENV=production
GATEWAY_INTERNAL_SECRET="${GATEWAY_INTERNAL_SECRET}"
GEMINI_API_KEY="${GEMINI_API_KEY}"
ENVFILE

# 3. Write gateway .env
echo "📦 Configuring gateway .env..."
cat << ENVFILE > gateway/.env
PORT=8000
HOST=${GATEWAY_HOST}
TRUST_PROXY_HOPS=2
NODE_ENV=production
AUTH_SERVICE_URL=http://localhost:6001
FEEDBACK_SERVICE_URL=http://localhost:6002
JWT_SECRET="${JWT_SECRET}"
GATEWAY_INTERNAL_SECRET="${GATEWAY_INTERNAL_SECRET}"
CLERK_SECRET_KEY="${CLERK_SECRET_KEY}"
CLERK_PUBLISHABLE_KEY="${CLERK_PUBLISHABLE_KEY}"
ENVFILE

# 4. Install all dependencies and generate Prisma clients
echo "📦 Installing packages across microservices..."
npm run install:all
echo "🔧 Generating Prisma clients..."
(cd auth-service && npx prisma generate)
(cd feedback-microservice && npx prisma generate)

# 5. Start/Restart services with PM2
echo "⚡ Starting services with PM2..."
(cd auth-service && { pm2 delete campus-auth 2>/dev/null || true; } && pm2 start src/server.js --name "campus-auth")
(cd feedback-microservice && { pm2 delete campus-feedback 2>/dev/null || true; } && pm2 start src/server.js --name "campus-feedback")
(cd gateway && { pm2 delete campus-gateway 2>/dev/null || true; } && pm2 start src/server.js --name "campus-gateway")

pm2 save

# 6. Fail the deploy if any service did not come up (e.g. a missing secret makes it exit on start)
echo "🩺 Checking service health..."
for url in http://localhost:8000/health http://localhost:6001/health http://localhost:6002/health; do
  ok=""
  for _ in $(seq 1 15); do
    if curl -fsS --max-time 3 "$url" > /dev/null; then ok=1; break; fi
    sleep 2
  done
  if [ -z "$ok" ]; then
    echo "❌ Health check failed: $url" >&2
    pm2 logs --nostream --lines 30 || true
    exit 1
  fi
  echo "   ✓ $url"
done

# 7. HTTPS for the API: Caddy terminates TLS on 443 with a free Let's Encrypt certificate and
#    forwards to the gateway on localhost:8000. Never fails the deploy: before the DNS record
#    and AWS ports 80/443 are in place, it only prints a warning.
setup_https() {
  # Files installed system-wide must be world-readable (the .env umask above is 077)
  umask 022
  echo "🔒 Setting up HTTPS for ${API_DOMAIN}..."
  if [ -f /usr/share/keyrings/caddy-stable-archive-keyring.gpg ]; then
    sudo -n chmod 644 /usr/share/keyrings/caddy-stable-archive-keyring.gpg /etc/apt/sources.list.d/caddy-stable.list 2> /dev/null || true
  fi
  if ! command -v caddy > /dev/null 2>&1; then
    if command -v apt-get > /dev/null 2>&1 && sudo -n true 2>/dev/null; then
      sudo -n apt-get update -qq
      sudo -n apt-get install -y -qq debian-keyring debian-archive-keyring apt-transport-https curl gnupg > /dev/null
      curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | sudo -n gpg --batch --yes --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
      curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' | sudo -n tee /etc/apt/sources.list.d/caddy-stable.list > /dev/null
      sudo -n chmod 644 /usr/share/keyrings/caddy-stable-archive-keyring.gpg /etc/apt/sources.list.d/caddy-stable.list
      sudo -n apt-get update -qq
      sudo -n apt-get install -y -qq caddy > /dev/null
    else
      echo "⚠️  Could not install Caddy automatically (needs apt-get and passwordless sudo)." >&2
    fi
  fi
  if command -v caddy > /dev/null 2>&1; then
    # Keep the client IP that Vercel puts in X-Forwarded-For; the gateway reads it (TRUST_PROXY_HOPS=2)
    sudo -n tee /etc/caddy/Caddyfile > /dev/null << CADDYFILE
{
  servers {
    trusted_proxies static 0.0.0.0/0 ::/0
  }
}

${API_DOMAIN} {
  encode gzip
  reverse_proxy 127.0.0.1:8000
}
CADDYFILE
    sudo -n systemctl enable caddy > /dev/null 2>&1 || true
    sudo -n systemctl reload caddy 2> /dev/null || sudo -n systemctl restart caddy
    ok=""
    for _ in $(seq 1 20); do
      if curl -fsS --max-time 5 --resolve "${API_DOMAIN}:443:127.0.0.1" "https://${API_DOMAIN}/health" > /dev/null 2>&1; then ok=1; break; fi
      sleep 3
    done
    if [ -n "$ok" ]; then
      echo "   ✓ https://${API_DOMAIN}/health (valid certificate)"
    else
      echo "⚠️  HTTPS not ready yet for ${API_DOMAIN}. Check: DNS A record points here, and AWS security group allows ports 80 and 443." >&2
      sudo -n journalctl -u caddy --no-pager -n 15 2> /dev/null | grep -iE "error|challenge|certificate|obtain" || true
    fi
  fi
}
if [ -n "$API_DOMAIN" ]; then
  setup_https || echo "⚠️  HTTPS setup hit an error; the API keeps running on port 8000." >&2
fi

echo ""
echo "========================================================="
echo "✅ All 3 Campus Feedback microservices are running on AWS!"
echo "========================================================="
pm2 status
