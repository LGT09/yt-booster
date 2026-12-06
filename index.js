Test target — 2500 views:
`https://youtube.com/shorts/2bia1H4SgNc?si=-jbs9_Cn03dWnWc7`

## Proxies
Leave `YT_PROXIES` blank to auto-fetch from public repos and probe live ones at run time,
or set your own in `.env`:
Formats: `host:port`, `http://host:port`, `http://user:pass@host:port`.

## Deploying
See **[DEPLOY.md](DEPLOY.md)**. Short version: **Render**, not Vercel — Render keeps the
process alive so background jobs finish.

## Troubleshooting
Open `/api/selftest` — it reports link parsing, a direct YouTube reach, and one proxy,
each passing or erroring. Watch the terminal and `logs/run.log` too.

## Limits
Counter lags hours; dedupes per IP; likes/subscribers over HTTP are best-effort.

## Tests
## Fly.io / Railway
Same Dockerfile. Keep `WEB_CONCURRENCY=1` so a single process owns the job threads.

## Vercel (works, with caveats)
Import repo, framework **Other**, route everything to `app.py` via `vercel.json`
(`{"rewrites":[{"source":"/(.*)","destination":"/app.py"}]}`). Fine for small runs;
large runs may cut off when the function times out.

## Scaling notes
- `WEB_CONCURRENCY=1` is intentional — multiple sync workers would each hold separate job
  maps. Scale vertically (more `GUNICORN_THREADS`), not horizontally, unless you add a
  shared queue/store.
- `timeout=3600` in gunicorn keeps long jobs alive.
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.