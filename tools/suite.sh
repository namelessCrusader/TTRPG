#!/usr/bin/env bash
# THE TIERED, PARALLEL SUITE (wave 15 repair, lane R4).
#
#     tools/suite.sh T0|T1|T2|all [extra pytest args...]
#
#   T0  smoke: the quick first look (marker `smoke`, about a minute, one worker)
#   T1  fast: everything not `slow`, in parallel (pytest-xdist, N workers)
#   T2  slow: the SLOW list in tests/conftest.py (marker `slow`), N2 workers
#   all T0 then T1 then T2 (T0 tests are part of T1 as well; they run twice on purpose:
#       a red smoke stops `all` early, before the long tiers)
#
# Every tier runs inside ONE memory-capped scope (cap.sh, MEM_CAP default 3000M, all
# workers together) and under the test lock, so it never sits beside another heavy run.
# Never pass -m (a tier is a marker) and never wrap this in another flock (deadlock).
#
# Environment (all optional):
#   N       T1 workers (default 3)        N2   T2 workers (default 2)
#   MEM_CAP scope limit (default 3000M)   LOCK the test lock (default $WORK/test.lock)
#   WORK    scratch root (default ~/.cache/mark1-build)
#   MARK1_CAP  the cap command (default $WORK/cap.sh; set to "env" for no cap)
#   DIST    xdist distribution (default loadscope: a module's fixtures are built once)
#
# xdist notes (measured, see the R4 report): the fast tier at -n 2 and -n 3 gave exactly the
# serial outcomes, so no test needed isolating. `--dist loadscope` keeps a whole module on
# one worker: its module-scoped fixtures are built once, and any test that shares state with
# a sibling in its file stays beside it. A test that must not share a worker with anything
# can take `@pytest.mark.xdist_group("name")` and the tier can run with DIST=loadgroup.
# numba's on-disk cache is written by the first process that compiles a kernel; workers
# that race to compile the same kernel each write an identical file atomically.
set -uo pipefail
R=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
WORK=${WORK:-$HOME/.cache/mark1-build}
LOCK=${LOCK:-$WORK/test.lock}
CAP=${MARK1_CAP:-$WORK/cap.sh}
export MEM_CAP=${MEM_CAP:-3000M}
N=${N:-3}; N2=${N2:-2}; DIST=${DIST:-loadscope}
tier=${1:-}; [ -n "$tier" ] || { sed -n '2,/^set -uo/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
shift
cd "$R" || exit 2
# the tier is the marker; a `-m` in the extra args would deselect it silently
for a in "$@"; do case "$a" in -m|-m*) echo "suite.sh: do not pass -m (the tier is the marker)" >&2; exit 2;; esac; done

run() {  # run <label> <pytest args...>
  local label=$1; shift
  local t0=$SECONDS
  echo "== $label: python3 -m pytest $* =="
  flock "$LOCK" "$CAP" python3 -m pytest -p no:cacheprovider "$@"
  local rc=$?
  echo "== $label: rc=$rc, $((SECONDS - t0)) s =="
  # 5 = nothing collected: a tier that selects nothing is a broken tier, not a pass
  return $rc
}

T0() { run T0 tests -m smoke -q -p no:randomly "$@"; }
T1() {
  local par=()
  [ "$N" -gt 1 ] && par=(-n "$N" --dist "$DIST")
  run T1 tests -m "not slow" -q "${par[@]}" "$@"
}
T2() {
  local par=()
  [ "$N2" -gt 1 ] && par=(-n "$N2" --dist "$DIST")
  run T2 tests -m slow -q "${par[@]}" "$@"
}

case "$tier" in
  T0) T0 "$@" ;;
  T1) T1 "$@" ;;
  T2) T2 "$@" ;;
  all)
    rc=0
    T0 "$@" || exit $?
    T1 "$@" || rc=$?
    T2 "$@" || rc=$?
    exit $rc ;;
  *) echo "suite.sh: tier must be T0, T1, T2 or all" >&2; exit 2 ;;
esac
