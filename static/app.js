lucide.createIcons();
const $ = (id) => document.getElementById(id);
let mode = "views";
let es = null;

const setMsg = (el, text, cls = "") => { el.textContent = text; el.className = "msg " + cls; };

document.querySelectorAll(".mode").forEach((b) =>
  b.addEventListener("click", () => {
    mode = b.dataset.mode;
    document.querySelectorAll(".mode").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
  }));

async function validate() {
  const url = $("url").value.trim();
  if (!url) { setMsg($("urlmsg"), "enter a link", "bad"); return false; }
  try {
    const r = await fetch("/api/validate", { method: "POST",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url }) });
    const d = await r.json();
    if (d.ok) { setMsg($("urlmsg"), `video id: ${d.video_id}`, "good"); return true; }
    setMsg($("urlmsg"), d.error || "invalid link", "bad"); return false;
  } catch { setMsg($("urlmsg"), "server unreachable", "bad"); return false; }
}
$("url").addEventListener("blur", validate);

$("saveProxies").addEventListener("click", async () => {
  const r = await fetch("/api/proxies", { method: "POST",
    headers: { "Content-Type": "application/json" }, body: JSON.stringify({ proxies: $("proxies").value }) });
  const d = await r.json();
  setMsg($("proxymsg"), d.loaded ? `${d.loaded} loaded` : "nothing to load", d.loaded ? "good" : "");
});

$("autofetch").addEventListener("click", async () => {
  $("autofetch").disabled = true;
  setMsg($("proxymsg"), "fetching + probing (~20-60s)...");
  try {
    const r = await fetch("/api/proxies/fetch", { method: "POST",
      headers: { "Content-Type": "application/json" }, body: JSON.stringify({ probe: true }) });
    const d = await r.json();
    if (d.ok) {
      setMsg($("proxymsg"), `${d.alive_total} live proxies ready`, "good");
      $("proxycount").textContent = d.alive_total ? `(${d.alive_total} live)` : "";
    } else setMsg($("proxymsg"), d.error || "fetch failed", "bad");
  } catch { setMsg($("proxymsg"), "fetch failed", "bad"); }
  finally { $("autofetch").disabled = false; }
});

$("go").addEventListener("click", async () => {
  const count = parseInt($("count").value, 10);
  if (!(await validate())) return;
  if (!count || count < 1) { setMsg($("urlmsg"), "enter an amount", "bad"); return; }
  $("go").disabled = true;
  try {
    const r = await fetch("/api/jobs", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: $("url").value.trim(), mode, count }) });
    const d = await r.json();
    if (!d.ok) { setMsg($("urlmsg"), d.error || "could not queue", "bad"); $("go").disabled = false; return; }
    $("panel").classList.remove("hidden");
    watch(d.job_id);
  } catch { $("go").disabled = false; }
});

function watch(jid) {
  if (es) es.close();
  es = new EventSource(`/api/jobs/${jid}/stream`);
  es.onmessage = (ev) => {
    const d = JSON.parse(ev.data);
    $("status").textContent = d.status;
    $("phase").textContent = d.phase || "";
    $("done").textContent = d.done;
    $("ok").textContent = d.ok;
    $("blocked").textContent = d.blocked;
    $("bar").style.width = `${Math.min(100, (d.done / d.total) * 100)}%`;
    if (d.status === "done" || d.status === "stopped") { es.close(); $("go").disabled = false; loadRecent(); }
  };
  $("stop").onclick = () => fetch(`/api/jobs/${jid}/stop`, { method: "POST" });
}

async function loadRecent() {
  try {
    const r = await fetch("/api/recent");
    const d = await r.json();
    $("recent").innerHTML = (d.jobs || []).slice(0, 10).map((j) =>
      `<li><span>${j.mode} · ${j.total} · <span class="tag">${j.ok} ok</span></span>
       <span>${j.status}</span></li>`).join("") || "<li>no jobs yet</li>";
  } catch { /* ignore */ }
}
loadRecent();