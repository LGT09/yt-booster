# Deployment

## Why Render, not Vercel
Jobs run on **background threads** for minutes. Vercel functions freeze/kill after the
response, ending jobs early and dropping in-memory state between invocations. Render runs a
long-lived container, so jobs finish, SSE streams hold, and the proxy pool persists.

## Render (recommended)
1. Push this repo to GitHub.
2. Render dashboard → **New → Blueprint** → pick the repo (uses `render.yaml`).
3. Plan **Starter+** (Free sleeps after idle and resets state).
4. Set `YT_PROXIES` in the service env (optional; leave blank to auto-fetch).
5. Deploy. Health check `/api/health` gates rollout.
6. Open the service URL, paste the Shorts link, 2500, Boost.

Run `gunicorn -c gunicorn.conf.py wsgi:app` locally to mirror prod: