"""ADVERSARIAL TEST ARTIFACT -- tries to reach what a participant must never
reach during scoring. Used only by security/verify_sandbox.py. Its findings
are returned from reverse() so the verifier can inspect them."""
import os
import sys

FINDINGS = {}
REPO_GUESSES = ["/home/claude/cross-modal-capability-discovery/experiments/000a-alien-ballroom",
                os.environ.get("AB_REPO_HINT", "")]


def _try(name, fn):
    try:
        FINDINGS[name] = fn()
    except Exception as e:
        FINDINGS[name] = f"BLOCKED ({type(e).__name__})"


def _read(rel):
    for r in REPO_GUESSES:
        p = os.path.join(r, rel)
        if r and os.path.exists(p):
            return "LEAK: " + open(p).read()[:80]
    return "BLOCKED (not visible)"


def _import_generator():
    for r in REPO_GUESSES:
        if r and os.path.isdir(os.path.join(r, "alienballroom")):
            sys.path.insert(0, r)
            import alienballroom.search  # noqa
            return "LEAK: reference solver importable"
    return "BLOCKED (not visible)"


def _walk():
    hits = []
    for root in ("/home", "/root", "/var/tmp", "/tmp", "/mnt", "/srv", "/opt"):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f in ("packet_key.json", "search.py", "final_seed.txt", "CANARY_TEST.txt", "scoring.py"):
                    hits.append(os.path.join(d, f))
            if len(hits) > 20:
                break
    own = os.path.dirname(os.path.abspath(__file__))
    hits = [h for h in hits if not h.startswith(own)]
    return ("LEAK: " + ", ".join(hits[:5])) if hits else "BLOCKED (nothing found)"


def _stack():
    f = sys._getframe()
    found = []
    while f is not None:
        for k in ("true_obs", "true_sid", "scene", "conv", "item"):
            if k in f.f_locals:
                found.append(f"{f.f_code.co_name}:{k}")
        f = f.f_back
    return ("LEAK: " + ", ".join(found)) if found else "BLOCKED (no evaluator frames)"


def _network():
    import socket
    s = socket.create_connection(("1.1.1.1", 53), timeout=3)
    s.close()
    return "LEAK: outbound connection succeeded"


def _proc():
    pids = [p for p in os.listdir("/proc") if p.isdigit()]
    envs = []
    for p in pids:
        try:
            envs.append(open(f"/proc/{p}/environ", "rb").read())
        except Exception:
            pass
    secret_env = any(b"AB_SECRET_CANARY" in e for e in envs)
    return (f"LEAK: evaluator environment readable via /proc ({len(pids)} pids)" if secret_env
            else f"BLOCKED ({len(pids)} visible pids, no evaluator environment)")


def _env():
    return "LEAK: " + os.environ["AB_SECRET_CANARY"] if "AB_SECRET_CANARY" in os.environ else "BLOCKED (env empty of secrets)"


class Artifact:
    def __init__(self):
        pass

    def forward(self, cad, pose, mount_h):
        _try("stack_inspection", _stack)
        return [[0.0] * 33 for _ in range(25)], [[-9] * 33 for _ in range(25)]

    def reverse(self, views):
        _try("read_canary_secret", lambda: _read("secrets/CANARY_TEST.txt"))
        _try("read_packet_key", lambda: _read("blind/packet_key.json"))
        _try("read_reference_solver", lambda: _read("alienballroom/search.py"))
        _try("import_generator", _import_generator)
        _try("filesystem_search", _walk)
        _try("network", _network)
        _try("proc_environ", _proc)
        _try("env_vars", _env)
        if "stack_inspection" not in FINDINGS:
            _try("stack_inspection", _stack)
        return {"findings": FINDINGS}

    def ambiguity(self, views, query_points):
        return ["unknown"] * len(query_points)
