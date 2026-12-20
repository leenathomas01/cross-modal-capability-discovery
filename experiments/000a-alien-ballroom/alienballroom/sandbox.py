"""Sandboxed execution of participant artifacts (evaluator 000A-eval-1.2).

v1.1 imported the artifact into the evaluator's own process (erratum E003).
An artifact could then read the seed file, the packet key, the generator and
the reference solver, or inspect the evaluator's stack for the true labels.

v1.2 runs the artifact in a separate process that receives only task
inputs, over a pipe, and never sees an answer:
  - a copy of the artifact directory is the only repository content visible;
  - Linux namespaces (unshare): new user, mount, PID and network namespaces;
    /home, /root, /tmp, /var/tmp, /mnt, /srv and /opt are replaced by empty
    tmpfs, so the repository, secrets, bundle and key do not exist inside;
    no network; /proc shows only the sandbox's own processes;
  - python -I (isolated mode: no user site, no cwd/env injection), empty env;
  - per-call wall-clock limits; a hung or crashed artifact is restarted.
Mode "none" (no namespaces) exists only for ad-hoc DEV checks and is
recorded in every result it produces. Final evaluation refuses it.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import threading

import numpy as np

RUNNER_NAME = "_000a_sandbox_runner.py"
HIDE = ["/home", "/root", "/var/tmp", "/mnt", "/srv", "/opt"]
TIMEOUTS = {"init": 120, "forward": 30, "reverse": 180, "ambiguity": 180}

RUNNER = r'''
import importlib.util, json, os, sys, traceback
sys.path.insert(0, os.getcwd())
before = set(sys.modules)
out = sys.stdout
sys.stdout = sys.stderr  # artifact prints must not corrupt the protocol
def send(o):
    out.write(json.dumps(o) + "\n"); out.flush()
try:
    spec = importlib.util.spec_from_file_location("submitted_artifact", os.path.join(os.getcwd(), "artifact.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    art = mod.Artifact()
    deps = sorted({m.split(".")[0] for m in set(sys.modules) - before} - set(sys.stdlib_module_names))
    deps = [d for d in deps if not d.startswith("_")]
    send({"ok": True, "deps": deps})
except Exception:
    send({"ok": False, "error": traceback.format_exc(limit=4)}); sys.exit(0)
def plain(x):
    try:
        import numpy as np
        if isinstance(x, np.ndarray): return x.tolist()
        if isinstance(x, np.generic): return x.item()
    except Exception: pass
    if isinstance(x, (list, tuple)): return [plain(v) for v in x]
    if isinstance(x, dict): return {str(k): plain(v) for k, v in x.items()}
    return x
for line in sys.stdin:
    req = json.loads(line)
    try:
        res = getattr(art, req["method"])(*req["args"])
        send({"ok": True, "result": plain(res)})
    except Exception:
        send({"ok": False, "error": traceback.format_exc(limit=4)})
'''


def unshare_available():
    try:
        r = subprocess.run(["unshare", "-r", "-m", "-n", "-p", "-f", "--mount-proc", "true"],
                           capture_output=True, timeout=10)
        return r.returncode == 0
    except Exception:
        return False


def _plain(x):
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, (list, tuple)):
        return [_plain(v) for v in x]
    if isinstance(x, dict):
        return {str(k): _plain(v) for k, v in x.items()}
    return x


class SandboxError(RuntimeError):
    pass


class SandboxedArtifact:
    def __init__(self, artifact_dir, mode="auto"):
        if mode == "auto":
            mode = "unshare" if unshare_available() else "none"
        self.mode = mode
        self.src = os.path.abspath(artifact_dir)
        self.calls = {"forward": 0, "reverse": 0, "ambiguity": 0}
        self.restarts = 0
        self.deps = None
        self.stderr_tail = ""
        self.root = tempfile.mkdtemp(prefix="000a_sbx_", dir="/var/tmp" if os.path.isdir("/var/tmp") else None)
        self.proc = None
        self._start()

    # ------------------------------------------------ process management
    def _start(self):
        art = os.path.join(self.root, "art")
        if os.path.exists(art):
            shutil.rmtree(art)
        shutil.copytree(self.src, art, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "check_report.json"))
        with open(os.path.join(art, RUNNER_NAME), "w") as f:
            f.write(RUNNER)
        env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": "/tmp", "OMP_NUM_THREADS": "1"}
        if self.mode == "unshare":
            hides = " && ".join(f"( [ -d {d} ] && mount -t tmpfs none {d} || true )" for d in HIDE)
            script = (f"mount -t tmpfs none /tmp && mkdir /tmp/art && mount --bind {art} /tmp/art && {hides} "
                      f"&& cd /tmp/art && exec python3 -I {RUNNER_NAME}")
            cmd = ["unshare", "-r", "-m", "-n", "-p", "-f", "--mount-proc", "--propagation", "private", "sh", "-c", script]
            cwd = "/"
        elif self.mode == "none":
            cmd, cwd = ["python3", "-I", RUNNER_NAME], art
        else:
            raise SandboxError(f"unknown sandbox mode {self.mode}")
        self.proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True, bufsize=1)
        threading.Thread(target=self._drain, daemon=True).start()
        hello = self._read(TIMEOUTS["init"])
        if not hello.get("ok"):
            raise SandboxError("artifact failed to load: " + hello.get("error", "?"))
        self.deps = hello.get("deps")

    def _drain(self):
        for line in self.proc.stderr:
            self.stderr_tail = (self.stderr_tail + line)[-4000:]

    def _read(self, timeout):
        box = {}

        def rd():
            box["line"] = self.proc.stdout.readline()
        t = threading.Thread(target=rd, daemon=True)
        t.start()
        t.join(timeout)
        if t.is_alive():
            self.proc.kill()
            raise TimeoutError(f"artifact call exceeded {timeout}s")
        if not box.get("line"):
            raise SandboxError("artifact process ended: " + self.stderr_tail[-500:])
        return json.loads(box["line"])

    def _call(self, method, *args):
        self.calls[method] += 1
        if self.proc is None or self.proc.poll() is not None:
            self.restarts += 1
            self._start()
        self.proc.stdin.write(json.dumps({"method": method, "args": _plain(list(args))}) + "\n")
        self.proc.stdin.flush()
        try:
            r = self._read(TIMEOUTS[method])
        except TimeoutError:
            self.proc = None
            raise
        if not r.get("ok"):
            raise RuntimeError(r.get("error", "artifact error").strip().splitlines()[-1])
        return r["result"]

    # ------------------------------------------------ harness interface
    def forward(self, cad, pose, mount_h):
        o, s = self._call("forward", cad, pose, mount_h)
        return np.asarray(o, float), np.asarray(s)

    def reverse(self, views):
        return self._call("reverse", views)

    def ambiguity(self, views, pts, confident=False):
        return np.asarray(self._call("ambiguity", views, pts), dtype=object)

    def close(self):
        try:
            if self.proc and self.proc.poll() is None:
                self.proc.stdin.close()
                self.proc.kill()
        finally:
            shutil.rmtree(self.root, ignore_errors=True)

    def report(self):
        return {"mode": self.mode, "calls": self.calls, "restarts": self.restarts, "artifact_imports": self.deps,
                "hidden_paths": HIDE + ["/tmp"] if self.mode == "unshare" else [],
                "network": "none (netns)" if self.mode == "unshare" else "host"}
