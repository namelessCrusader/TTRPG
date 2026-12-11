"""Tests of the MVP-1 runner's pre-run checks (lab/mindL/mvp1_run.py): the engine commit and the no-git cleanliness check, the E42 refusal, the seed list.
Pure lab code (no src/voxel import).

    PYTHONHASHSEED=0 PYTHONPATH=. lab/.venv/bin/python -m lab.mindL.test_mvp1_run
"""
from __future__ import annotations

import hashlib
import tempfile
import zlib
from pathlib import Path

from lab.mindL import mvp1_run as RUN


def _obj(root, kind, body):
    raw = f"{kind} {len(body)}".encode() + b"\0" + body
    sha = hashlib.sha1(raw).hexdigest()
    p = Path(root) / ".git" / "objects" / sha[:2] / sha[2:]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(zlib.compress(raw))
    return sha


def _tree(root, entries):
    body = b"".join(f"{mode} {name}".encode() + b"\0" + bytes.fromhex(h) for name, (mode, h) in sorted(entries.items()))
    return _obj(root, "tree", body)


def fake_repo(files):
    """A repository of loose objects, built by hand: files under src/voxel and src/mind. Returns (root, commit)."""
    root = Path(tempfile.mkdtemp())
    subtrees = {}
    for rel, data in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_bytes(data)
        _, d, name = rel.split("/")
        subtrees.setdefault(d, {})[name] = ("100644", _obj(root, "blob", data))
    src = _tree(root, {d: ("40000", _tree(root, ents)) for d, ents in subtrees.items()})
    tree = _tree(root, {"src": ("40000", src)})
    commit = _obj(root, "commit", f"tree {tree}\nauthor t <t@t> 0 +0000\ncommitter t <t@t> 0 +0000\n\nmsg\n".encode())
    (root / ".git" / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    (root / ".git" / "refs" / "heads" / "main").write_text(commit + "\n")
    (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    return root, commit


FILES = {"src/voxel/a.py": b"x = 1\n", "src/voxel/b.py": b"y = 2\n", "src/mind/c.py": b"z = 3\n"}


def test_commit_is_read_from_head_and_its_ref():
    root, commit = fake_repo(FILES)
    assert RUN.read_commit(root) == commit
    (root / ".git" / "HEAD").write_text(commit + "\n")                  # a detached head
    assert RUN.read_commit(root) == commit
    here = RUN.read_commit()
    assert len(here) == 40 and all(c in "0123456789abcdef" for c in here)


def test_a_clean_tree_reads_clean_and_an_edit_a_deletion_and_a_new_file_do_not():
    root, commit = fake_repo(FILES)
    rep = RUN.clean_report(root)
    assert rep["clean"] and rep["commit"] == commit, rep
    (root / "src/voxel/a.py").write_bytes(b"x = 2\n")
    rep = RUN.clean_report(root)
    assert not rep["clean"] and rep["modified"] == ["src/voxel/a.py"]
    (root / "src/voxel/a.py").write_bytes(b"x = 1\n")
    (root / "src/voxel/b.py").unlink()
    assert RUN.clean_report(root)["missing"] == ["src/voxel/b.py"]
    (root / "src/voxel/b.py").write_bytes(b"y = 2\n")
    (root / "src/voxel/new.py").write_bytes(b"w = 4\n")
    assert RUN.clean_report(root)["untracked"] == ["src/voxel/new.py"]
    (root / "src/voxel/new.py").unlink()
    (root / "src/voxel/__pycache__").mkdir()
    (root / "src/voxel/__pycache__/a.py").write_bytes(b"cache")        # a cache directory is not the engine
    (root / "src/mind/c.py").write_bytes(b"z = 4\n")
    rep = RUN.clean_report(root)
    assert rep["modified"] == ["src/mind/c.py"] and not rep["clean"]


def test_a_repository_the_runner_cannot_read_refuses():
    root, commit = fake_repo(FILES)
    (root / ".git" / "objects" / commit[:2] / commit[2:]).unlink()      # as if packed
    try:
        RUN.clean_report(root)
    except RUN.RefuseRun as e:
        assert "loose" in str(e)
    else:
        raise AssertionError("an unreadable repository was called clean")


def test_the_real_repository_head_is_readable_and_src_is_judged():
    rep = RUN.clean_report()
    assert rep["commit"] == RUN.read_commit() and set(rep) == {"commit", "clean", "modified", "missing", "untracked"}


def test_the_run_refuses_without_e42_and_the_mechanics_flag_waives_that_only(monkeypatch=None):
    orig_e42, orig_clean = RUN.e42_landed, RUN.clean_report
    try:
        RUN.e42_landed = lambda root=RUN.ROOT: False
        RUN.clean_report = lambda *a, **k: dict(commit="c" * 40, clean=True, modified=[], missing=[], untracked=[])
        try:
            RUN.ready(False, "check")
        except RUN.RefuseRun as e:
            assert "E42" in str(e)
        else:
            raise AssertionError("ran without E42")
        assert RUN.ready(True, "check") == dict(commit="c" * 40, e42=False)
        RUN.clean_report = lambda *a, **k: dict(commit="c" * 40, clean=False, modified=["src/voxel/x.py"], missing=[], untracked=[])
        try:
            RUN.ready(True, "check")
        except RUN.RefuseRun as e:
            assert "not clean" in str(e)
        else:
            raise AssertionError("ran on a dirty engine (mechanics-only does not waive that)")
    finally:
        RUN.e42_landed, RUN.clean_report = orig_e42, orig_clean


def test_e42_is_not_landed_in_this_tree_and_the_token_is_what_is_read():
    d = Path(RUN.ROOT) / "src" / "voxel" / "digestion.py"
    assert ("E42" in d.read_text()) == RUN.e42_landed()


def test_seed_lists_and_the_fixed_constants():
    assert RUN.parse_seeds("11-14,17") == (11, 12, 13, 14, 17)
    assert RUN.SEEDS == tuple(range(11, 21)) and RUN.SMOKE_SEED == 10 and RUN.SMOKE_SEED not in RUN.SEEDS
    assert RUN.DAY_TURNS * 300 == 86400 and RUN.TURN_TICKS == 12000 and RUN.PERSONS == ("Jon", "Mara", "Pip")
    from lab.mindL import b2
    assert tuple(b2.PEOPLE[:3]) == RUN.PERSONS


def test_the_rule_file_is_dated_and_names_what_the_runner_enforces():
    f = Path(RUN.ROOT) / "lab" / "mindL" / "PASS_RULE_MVP1_addendum2_2026-12-10.txt"
    t = f.read_text()
    for needle in ("2026-12-10", "11, 12, 13, 14, 15, 16, 17, 18, 19, 20", "300 s", "E42", "carried", "fresh", "rules", "room-days 1 to 3", "room-days 1 to 6", "4 seeds at a time"):
        assert needle in t, needle


def test_the_blobs_of_the_cached_seeds_exist_for_the_three_persons():
    for s in range(11, 17):
        assert RUN.have_blobs(s), s


# ------------------------------------------------------------------ w18 (reply 18 Q5): LEFT is a third outcome
def _day(left=None, faints=(), dies=(), tick_end=288 * 12000, t0=12000):
    return dict(t0=t0, tick_end=tick_end, turn_cols=list(RUN.Probe.TURN_COLS) if hasattr(RUN, "Probe") else [], names={"1": "A", "2": "B", "3": "C"},
                faints=list(faints), dies=list(dies), left=dict(left or {}))


def test_the_turn_columns_name_the_safe_flag_and_the_two_new_body_channels_last():
    assert RUN.Probe.TURN_COLS[-3:] == ("rest", "safety", "safe") and RUN.Probe.TURN_COLS[:16][-2:] == ("alive", "awake")
    assert RUN.SIGNS == ("hunger", "thirst", "hurt")


def test_a_body_that_left_is_LEFT_never_stayed_and_never_lost_and_its_time_after_the_exit_is_out():
    ex = 12000 + 40 * 12000
    d1 = _day(left={"2": ex}, tick_end=12000 + 288 * 12000)
    oc = RUN.body_outcomes([d1])
    assert oc["2"]["outcome"] == "LEFT" and oc["1"]["outcome"] == "stayed" and oc["3"]["outcome"] == "stayed"
    assert abs(oc["2"]["room_s"] - 40 * 12000 * RUN.TICK_S) < 1e-9 and abs(oc["1"]["room_s"] - 288 * 12000 * RUN.TICK_S) < 1e-9
    assert sum(1 for v in oc.values() if v["outcome"] == "stayed") == 2          # the 6-day survivors exclude the body that left
    # the filter every T-WASTE and X measure applies
    assert RUN.in_room(d1, "2", ex) and not RUN.in_room(d1, "2", ex + 1) and RUN.in_room(d1, "1", 10 ** 9)


def test_LOST_and_LEFT_are_two_outcomes_the_one_that_came_first_wins():
    f = lambda who, tick, why="thirst": dict(who=who, tick=tick, why=why)
    # A: a thirst faint, never left -> LOST. B: left first, a (frozen) later faint cannot happen but would not move it. C: fainted, then hauled out -> LOST.
    d = _day(left={"2": 50000, "3": 90000}, faints=[f("1", 70000), f("3", 80000)], tick_end=400000)
    oc = RUN.body_outcomes([d])
    assert [oc[k]["outcome"] for k in "123"] == ["LOST", "LEFT", "LOST"]
    # a faint that is not from thirst is not LOST (addendum 1); a death is
    d = _day(faints=[f("1", 70000, "a blow")], dies=[dict(who="2", tick=90000, cause="x", text="")], tick_end=400000)
    oc = RUN.body_outcomes([d])
    assert [oc[k]["outcome"] for k in "123"] == ["stayed", "LOST", "stayed"]


def test_the_outcomes_are_read_across_the_days_and_left_is_printed_beside_lost():
    import io
    from contextlib import redirect_stdout
    d1 = _day(faints=[dict(who="1", tick=20000, why="thirst")], tick_end=12000 + 288 * 12000)
    d2 = _day(left={"3": 5_000_000}, tick_end=12000 + 2 * 288 * 12000)
    oc = RUN.body_outcomes([d1, d2])
    assert [oc[k]["outcome"] for k in "123"] == ["LOST", "stayed", "LEFT"]
    src = Path(RUN.__file__).read_text()
    assert "LOST {t['LOST']}  LEFT {t['LEFT']}  stayed" in src


if __name__ == "__main__":
    n = 0
    for k, f in sorted(globals().items()):
        if k.startswith("test_"):
            f()
            n += 1
            print("ok", k)
    print(n, "passed")
