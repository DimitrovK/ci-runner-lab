"""Collect timing for every run of ci.yml: queue wait, job duration, build/test seconds, machine."""
import json, subprocess, re, sys
from datetime import datetime
R = "DimitrovK/ci-runner-lab"
def gh(*a): return subprocess.run(["gh", *a], capture_output=True, text=True).stdout
def ts(s): return datetime.fromisoformat(s.replace("Z", "+00:00"))
runs = json.loads(gh("api", f"repos/{R}/actions/runs?per_page=100"))["workflow_runs"]
rows = []
for r in runs:
    if r["status"] != "completed": continue
    j = json.loads(gh("api", f"repos/{R}/actions/runs/{r['id']}/jobs"))["jobs"][0]
    log = gh("api", f"repos/{R}/actions/jobs/{j['id']}/logs")
    g = lambda k: (re.search(rf"\b{k}=(\d+)", log) or [None, None])[1]
    model = (re.search(r"model name\s*:\s*(.+)", log) or [None, ""])[1].strip()
    rows.append(dict(name=r["display_title"], id=r["id"], concl=j["conclusion"], runner=j.get("runner_name"),
        queue_s=(ts(j["started_at"]) - ts(r["created_at"])).total_seconds(),
        job_s=(ts(j["completed_at"]) - ts(j["started_at"])).total_seconds(),
        toolchain_s=g("toolchain_s"), build_s=g("build_s"), test_s=g("test_s"), cpus=g("cpus"), mem=g("mem"), cpu=model[:40]))
rows.sort(key=lambda x: x["id"])
for x in rows: print(json.dumps(x))
