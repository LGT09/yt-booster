import time

from core.config import Settings
from core.jobs import JobManager
from core.urlparse import extract_video_id

def test_submit_resolves_shorts(monkeypatch):
    mgr = JobManager(Settings())
    monkeypatch.setattr(mgr, "_run", lambda job: None)
    job = mgr.submit("https://youtube.com/shorts/2bia1H4SgNc", "views", 10)
    assert "/shorts/2bia1H4SgNc" in job.url
    assert extract_video_id(job.url) == "2bia1H4SgNc"
    assert job.total == 10

def test_snapshot_shape():
    mgr = JobManager(Settings())
    mgr._run = lambda job: None
    job = mgr.submit("https://youtu.be/2bia1H4SgNc", "views", 5)
    snap = job.snapshot()
    for k in ("job_id", "status", "done", "ok", "blocked", "total"):
        assert k in snap
    time.sleep(0.05)