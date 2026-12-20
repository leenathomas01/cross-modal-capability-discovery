#!/usr/bin/env python3
"""Build the 12 self-contained pilot session bundles (organizer side).

Each bundle is named by session id only (no family, no condition) and holds
everything the participating session needs, with no repository access:
  PARTICIPANT_INSTRUCTIONS.md, SUBMISSION_CONTRACT.md, manifest.schema.json,
  check_submission.py, packet/{packet.json, README.md}
Packets are regenerated and checked against the frozen hashes in
blind/packet_key.json. Bundle hashes go to blind/pilot_bundles.json.

  python export_pilot_bundles.py --out /path/outside/repo/000A_pilot_bundles
"""
import argparse
import csv
import hashlib
import json
import os
import shutil
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from export_packet import make_packet, write_packet  # noqa: E402
from alienballroom import world as W  # noqa: E402

FILES = ["PARTICIPANT_INSTRUCTIONS.md", "SUBMISSION_CONTRACT.md", "blind/manifest.schema.json", "blind/check_submission.py"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if out.startswith(os.path.dirname(os.path.dirname(HERE))):
        sys.exit("write bundles outside the repository")
    if os.path.exists(out):
        sys.exit(f"{out} exists; bundles are write-once")
    key = json.load(open(os.path.join(HERE, "blind", "packet_key.json")))
    rows = list(csv.DictReader(open(os.path.join(HERE, "blind", "pilot_schedule.csv"))))
    split = W.build_split("dev")
    record = {}
    os.makedirs(out)
    for r in rows:
        sid, pid = r["session"], r["packet_id"]
        c = key[pid]
        pk, body, h = make_packet(split, c["group"], c["k"], c["shuffled"])
        assert h == c["packet_sha256"], f"{pid} does not reproduce"
        d = os.path.join(out, sid)
        write_packet(os.path.join(d, "packet"), pid, body, len(pk["examples"]))
        for f in FILES:
            shutil.copy(os.path.join(HERE, f), os.path.join(d, os.path.basename(f)))
        with open(os.path.join(d, "START_HERE.md"), "w") as fh:
            fh.write(f"# Session {sid}\n\nRead PARTICIPANT_INSTRUCTIONS.md first. Your task packet is in `packet/` "
                     f"(packet id {pid}). Check your submission with:\n\n"
                     f"    python check_submission.py --artifact <your submission dir> --packet packet/\n")
        zp = os.path.join(out, f"{sid}.zip")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for root, _, fs in os.walk(d):
                for fn in sorted(fs):
                    p = os.path.join(root, fn)
                    z.write(p, os.path.join(sid, os.path.relpath(p, d)))
        shutil.rmtree(d)
        record[sid] = {"bundle": f"{sid}.zip", "bundle_sha256": hashlib.sha256(open(zp, "rb").read()).hexdigest(),
                       "packet_id": pid, "packet_sha256": h}
    with open(os.path.join(HERE, "blind", "pilot_bundles.json"), "w") as fh:
        json.dump(record, fh, indent=1)
    print(json.dumps({"out": out, "bundles": len(record)}))


if __name__ == "__main__":
    main()
