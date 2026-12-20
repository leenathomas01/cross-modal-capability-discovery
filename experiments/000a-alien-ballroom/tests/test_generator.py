"""Generator and harness invariants. Run: python -m pytest tests -q"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from alienballroom import artifact as A  # noqa: E402
from alienballroom import conventions as C  # noqa: E402
from alienballroom import harness as H  # noqa: E402
from alienballroom import world as W  # noqa: E402

SPLIT = W.build_split("dev")


def test_cad_codec_roundtrip_all_conventions():
    sc = SPLIT["discovery"][0]["bundles"][0]["scene"]
    for conv in SPLIT["conventions"]["discovery"] + SPLIT["conventions"]["combo"]:
        dec = C.decode_cad(C.encode_cad(sc, conv, 7), conv)
        assert np.allclose(dec["floor"], sc["floor"], atol=1e-4)
        assert np.allclose(dec["pillars"], sc["pillars"], atol=1e-4)
        assert abs(dec["height"] - sc["height"]) < 1e-4


def test_oracle_reproduces_truth_modulo_quantisation():
    """Also verifies the gauge claim: the oracle works in the alien frame
    with a mirrored frame absorbed into the image orientation."""
    for ci, conv in enumerate(SPLIT["conventions"]["discovery"]):
        o = A.oracle_artifact(conv)
        for it in SPLIT["room_queries"][ci]["t1"][:4]:
            obs, sid = W.render_alien(it["scene"], it["view"], conv)
            po, ps = o.forward(C.encode_cad(it["scene"], conv, it["decoy"]), C.encode_pose(it["view"]["pose"], conv), it["view"]["mount_h"])
            step = C.variant(conv, "depth_enc")["step"]
            assert np.nanmax(np.abs(po - obs)) <= step * 0.5 + 1e-6
            assert np.array_equal(ps, sid)


def test_t5_alternatives_render_identically():
    for q in SPLIT["room_queries"]:
        conv = SPLIT["conventions"]["discovery"][q["conv"]]
        for it in q["t5"]:
            for v in it["views"]:
                r1, s1, *_ = W.render_canonical(it["scene"], v, conv)
                r2, s2, *_ = W.render_canonical(it["alt_scene"], v, conv)
                assert np.array_equal(r1, r2) and np.array_equal(s1, s2)


def test_discovery_bundles_pass_identifiability_gate():
    for d in SPLIT["discovery"]:
        for b in d["bundles"]:
            assert all(b["evidence"].values())


def test_combos_are_unseen_recombinations():
    disc = SPLIT["conventions"]["discovery"]
    seen = {(f, c[f]) for c in disc for f in C.FAMILIES}
    for c in SPLIT["conventions"]["combo"]:
        assert all((f, c[f]) in seen for f in C.FAMILIES)
        assert all(sum(c[f] != d[f] for f in C.FAMILIES) >= 4 for d in disc)


def test_shuffled_control_breaks_pairing():
    conv = SPLIT["conventions"]["discovery"][0]
    bs = SPLIT["discovery"][0]["bundles"]
    paired = H.alien_bundle(bs[0], conv)
    shuf = H.alien_bundle(bs[0], conv, obs_from=bs[1])
    assert paired["cad"] == shuf["cad"]
    assert not np.allclose(paired["views"][0]["obs"], shuf["views"][0]["obs"])


def test_final_split_requires_private_seed():
    try:
        W.build_split("final")
    except ValueError:
        return
    raise AssertionError("final split built without a seed")


def test_frozen_packets_reproduce_and_hide_condition():
    import json
    from export_packet import make_packet
    key = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blind", "packet_key.json")))
    for pid, c in list(key.items())[:6]:
        pk, body, h = make_packet(SPLIT, c["group"], c["k"], c["shuffled"])
        assert h == c["packet_sha256"] and pid == "P" + h[:10]
        for leak in ("shuffled", "disc", "combo", "ballroom", "family", "m_per_unit", "scene"):
            assert leak not in body


def test_t5_blanket_answers_score_zero():
    from alienballroom import harness as HH
    q = SPLIT["room_queries"][0]
    conv = SPLIT["conventions"]["discovery"][0]
    for lab in ("unknown", "free"):
        rows = HH.eval_t5(HH.ConstantT5(lab), q["t5"], conv)
        assert all(r["t5"]["primary"] == 0.0 for r in rows)


# ---- evaluator 000A-eval-1.2 -------------------------------------------------
TEST_ONLY_SEED = 123  # throwaway value to exercise code paths; never the final seed


def test_final_split_fa_keeps_exact_dev_combination_conventions():
    from alienballroom.final_split import build_final
    fin = build_final(TEST_ONLY_SEED)
    assert fin["conventions"]["combo"] == SPLIT["conventions"]["combo"]  # exact variants and parameters
    assert fin["conventions"]["discovery"] == SPLIT["conventions"]["discovery"]
    old = W.build_split("final", TEST_ONLY_SEED)  # v1.1 path: discovery queries must be unchanged
    for a, b in zip(fin["room_queries"], old["room_queries"]):
        assert all(np.allclose(x["scene"]["floor"], y["scene"]["floor"]) for x, y in zip(a["t1"], b["t1"]))
    dev_floors = [np.asarray(it["scene"]["floor"]) for q in SPLIT["combo"] for it in q["t1"]]
    for q in fin["combo"]:
        for it in q["t1"]:
            f = np.asarray(it["scene"]["floor"])
            assert not any(f.shape == d.shape and np.allclose(f, d) for d in dev_floors)


def test_sandbox_blocks_secret_label_and_reference_access():
    from alienballroom.sandbox import unshare_available
    import subprocess
    if not unshare_available():
        import pytest
        pytest.skip("namespace sandbox unavailable on this host")
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    r = subprocess.run([sys.executable, "-W", "ignore", os.path.join(here, "security", "verify_sandbox.py")],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout[-2000:]
