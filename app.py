from __future__ import annotations

import json
import os
import time
import traceback

from dotenv import load_dotenv

load_dotenv()

from flask import Flask, Response, jsonify, render_template, request  # noqa: E402

from core.config import Settings  # noqa: E402
from core.jobs import JobManager  # noqa: E402
from core.urlparse import extract_video_id  # noqa: E402

app = Flask(__name__)
SETTINGS = Settings.load()
MANAGER = JobManager(SETTINGS)

@app.errorhandler(Exception)
def on_error(exc):
    traceback.print_exc()
    return jsonify({"ok": False, "error": f"{type(exc).__name__}: {exc}"}), 500

@app.get("/")
def index() -> str:
    return render_template("index.html")

@app.get("/favicon.ico")
def favicon():
    return Response(status=204)

@app.get("/api/health")
def health():
    return jsonify({"ok": True, "proxies": MANAGER.pool.total,
                    "alive": MANAGER.pool.alive, "env_proxies": bool(SETTINGS.proxy.env_raw)})

@app.get("/api/recent")
def recent():
    return jsonify({"ok": True, "jobs": MANAGER.recent()})

@app.get("/api/selftest")
def selftest():
    import requests

    out: dict = {"parse": None, "direct": None, "proxy": None}
    try:
        out["parse"] = extract_video_id("https://youtube.com/shorts/2bia1H4SgNc?si=x") == "2bia1H4SgNc"
    except Exception as exc:  # noqa: BLE001
        out["parse"] = f"ERR {exc}"
    try:
        r = requests.get("https://www.youtube.com/generate_204", timeout=10)
        out["direct"] = r.status_code
    except Exception as exc:  # noqa: BLE001
        out["direct"] = f"ERR {exc}"
    proxy = MANAGER.pool.acquire()
    if proxy:
        try:
            r = requests.get("https://www.youtube.com/generate_204",
                             proxies={"http": proxy, "https": proxy}, timeout=10)
            out["proxy"] = {"proxy": proxy, "status": r.status_code}
        except Exception as exc:  # noqa: BLE001
            out["proxy"] = {"proxy": proxy, "err": str(exc)}
    else:
        out["proxy"] = "no proxy loaded"
    return jsonify(out)

@app.post("/api/proxies")
def set_proxies():
    data = request.get_json(force=True, silent=True) or {}
    return jsonify({"ok": True, "loaded": MANAGER.set_proxies(data.get("proxies", ""))})

@app.post("/api/proxies/fetch")
def fetch_proxies():
    from core import proxy_fetch

    data = request.get_json(force=True, silent=True) or {}
    try:
        cands = proxy_fetch.gather(int(data.get("limit", SETTINGS.proxy.max_fetch)))
        alive = proxy_fetch.probe_all(cands, SETTINGS.probe.concurrency, SETTINGS.probe.timeout)
        added = MANAGER.pool.extend(alive)
        SETTINGS.proxy.enabled = MANAGER.pool.total > 0
        return jsonify({"ok": True, "found": len(cands), "added": added,
                        "alive_total": MANAGER.pool.alive})
    except Exception as exc:  # noqa: BLE001
        return jsonify({"ok": False, "error": str(exc)}), 503

@app.post("/api/validate")
def validate():
    data = request.get_json(force=True, silent=True) or {}
    try:
        vid = extract_video_id(data.get("url", ""))
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 420
    except Exception as exc:  # noqa: BLE001
        return jsonify({"ok": False, "error": f"{type(exc).__name__}: {exc}"}), 505
    return jsonify({"ok": True, "video_id": vid})

@app.post("/api/jobs")
def create_job():
    data = request.get_json(force=True, silent=True) or {}
    url, mode = data.get("url", ""), data.get("mode", "views")
    try:
        count = int(data.get("count", 0))
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "amount must be a number"}), 401
    if mode not in {"views", "likes", "subscribers"}:
        return jsonify({"ok": False, "error": "bad mode"}), 406
    if not (1 <= count <= 1_000_000):
        return jsonify({"ok": False, "error": "amount must be 1..1,000,000"}), 411
    try:
        job = MANAGER.submit(url, mode, count)
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 419
    return jsonify({"ok": True, "job_id": job.id, "url": job.url})

@app.get("/api/jobs/<jid>")
def job_status(jid: str):
    job = MANAGER.get(jid)
    if not job:
        return jsonify({"ok": False, "error": "not found"}), 405
    return jsonify(job.snapshot())

@app.post("/api/jobs/<jid>/stop")
def stop_job(jid: str):
    job = MANAGER.get(jid)
    if job:
        job.stop.set()
    return jsonify({"ok": True})

@app.get("/api/jobs/<jid>/stream")
def stream(jid: str):
    def gen():
        while True:
            job = MANAGER.get(jid)
            if not job:
                yield "event: end\ndata: gone\n\n"
                return
            snap = job.snapshot()
            yield f"data: {json.dumps(snap)}\n\n"
            if snap["status"] in {"done", "stopped"}:
                yield "event: end\ndata: finished\n\n"
                return
            time.sleep(1.0)
    return Response(gen(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

if __name__ == "__main__":
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", "8100"))
    print(f"-> http://{host}:{port} (proxies: {MANAGER.pool.total})")
    app.run(host=host, port=port, threaded=True, debug=False)