"""Methodology freeze + drift detection (DECISIONS §10.3, deterministic)."""

from pathlib import Path

from assay.freeze import compute_freeze, verify_freeze, write_freeze

ROOT = Path(__file__).resolve().parents[2]


def test_freeze_is_deterministic_and_detects_drift(tmp_path):
    repo = tmp_path
    (repo / "assay/score").mkdir(parents=True)
    for m in ("assay/schema.py", "assay/score/t1.py", "assay/score/t2.py",
              "assay/score/t3.py", "assay/score/negative.py", "assay/isolation.py",
              "assay/stats.py", "assay/trust.py",
              "assay/validity.py", "assay/antigaming.py"):
        (repo / m).write_text(f"# {m}\n")
    corp = repo / "corpus/x.jsonl"
    corp.parent.mkdir(parents=True)
    corp.write_text('{"id":"a"}\n')

    fz1 = compute_freeze(repo, [corp], "v1")
    fz2 = compute_freeze(repo, [corp], "v1")
    assert fz1.protocol == fz2.protocol  # deterministic

    write_freeze(repo, [corp], "v1")
    assert verify_freeze(repo).frozen is True

    # tamper the protocol AFTER freeze ⇒ drift detected, HALT
    (repo / "assay/stats.py").write_text("# CHANGED\n")
    dr = verify_freeze(repo)
    assert dr.frozen is False and "assay/stats.py" in dr.drifted

    # tamper the corpus ⇒ drift detected
    (repo / "assay/stats.py").write_text("# assay/stats.py\n")  # restore
    corp.write_text('{"id":"a"}\n{"id":"b"}\n')
    assert "corpus/x.jsonl" in verify_freeze(repo).drifted


def test_real_repo_freeze_roundtrips(tmp_path):
    # the live protocol modules all exist and hash stably. The set grew
    # 8→9: the scenario-gated NEGATIVE oracle (assay/score/negative.py)
    # decides pass/fail ⇒ it is protocol and MUST be frozen+hashed
    # (CORPUS-VALIDITY-FIX-BRIEF §2; surfaced, not hidden).
    fz = compute_freeze(ROOT, [ROOT / "corpus/rust-cc/rust-cc.jsonl"], "test")
    assert len(fz.protocol) == 10 and all(len(h) == 64 for h in fz.protocol.values())
