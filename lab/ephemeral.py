"""One CI run on a throwaway Droplet.
usage: ephemeral.py <size> <mode stock|baked> <tag> [image]
Times: trigger -> droplet created -> active -> runner online -> job started -> job done -> droplet deleted."""
import json, subprocess, sys, time, uuid
R = "DimitrovK/ci-runner-lab"; RV = "2.338.2"
size, mode, tag = sys.argv[1:4]; image = sys.argv[4] if len(sys.argv) > 4 else "ubuntu-24-04-x64"
region = sys.argv[5] if len(sys.argv) > 5 else "lon1"
name = f"eph-{uuid.uuid4().hex[:6]}"
def sh(*a, check=True):
    p = subprocess.run(a, capture_output=True, text=True)
    if check and (p.returncode or '"errors"' in p.stdout[:20]): raise SystemExit(p.stderr + p.stdout[:500])
    return p.stdout
T = {}; t0 = time.time(); mark = lambda k: T.setdefault(k, round(time.time() - t0, 1))
jit = json.loads(sh("gh", "api", "-X", "POST", f"repos/{R}/actions/runners/generate-jitconfig",
    "-f", f"name={name}", "-F", "runner_group_id=1", "-f", "labels[]=self-hosted", "-f", f"labels[]={name}",
    "-f", "work_folder=_work"))
ud = open("userdata.tpl").read().replace("__MODE__", mode).replace("__RV__", RV).replace("__JIT__", jit["encoded_jit_config"])
open(f"/tmp/{name}.ud", "w").write(ud)
sh("gh", "workflow", "run", "ci.yml", "-R", R, "-f", f"runner={name}", "-f", "cache=false", "-f", f"tag={tag}")
mark("triggered")
d = json.loads(sh("doctl", "compute", "droplet", "create", name, "--size", size, "--image", image, "--region", region,
    "--user-data-file", f"/tmp/{name}.ud", "--tag-name", "ci-runner-lab", "-o", "json"))[0]
did = d["id"]; mark("create_returned")
try:
    while True:
        s = json.loads(sh("doctl", "compute", "droplet", "get", str(did), "-o", "json"))[0]["status"]
        if s == "active": mark("active"); break
        time.sleep(2)
    rid = None
    while True:
        rs = json.loads(sh("gh", "api", f"repos/{R}/actions/runners"))["runners"]
        me = [r for r in rs if r["name"] == name]
        if me and me[0]["status"] == "online": mark("runner_online")
        if me and me[0]["busy"]: mark("job_running"); break
        if not me and "runner_online" in T: break
        time.sleep(2)
    run = None
    while True:
        runs = json.loads(sh("gh", "api", f"repos/{R}/actions/runs?per_page=20"))["workflow_runs"]
        run = next((r for r in runs if name in r["display_title"]), None)
        if run and run["status"] == "completed": mark("run_completed"); break
        time.sleep(3)
finally:
    sh("doctl", "compute", "droplet", "delete", str(did), "-f", check=False); mark("deleted")
print(json.dumps(dict(name=name, size=size, mode=mode, tag=tag, run_id=run and run["id"], **T)))
