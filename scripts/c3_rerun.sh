#!/usr/bin/env bash
# Complete rerun of the C3 experiments, stage by stage. It can be stopped and started again:
# every finished point is cached under $OUT/points and skipped the next time, as long as the code
# under src/satisac (without post/) has not changed.
#
# What is new under $OUT is committed and pushed every ten minutes and after each stage, so an
# interrupted run loses at most the points in work. A text given in COMMIT_TRAILER is appended to
# the commit messages. Start it from the repository root as a job that the session keeps track of:
# a cloud machine is suspended when its session is idle, and a detached process dies with it.
#
#   scripts/c3_rerun.sh
#
# The last line of the log says "all stages done" only if every stage ended without an error and
# every file expected of it is there; otherwise it names what is missing.
#
# Settings (environment): OUT, WORKERS, PY, FRONTS (names in the order to run), STAGES_AFTER
# (stages after the first two fronts), LATE_STAGES (after all fronts), PUSH=0 to commit only.
set -u
cd "$(dirname "$0")/.."
OUT=${OUT:-results/c3/data_rerun}
WORKERS=${WORKERS:-3}
PY=${PY:-.venv/bin/python}
FRONTS=${FRONTS:-"s8_nadir_p2_k4 k8_vsat_p2_k4 s8_nadir_p2_k4_obo3 s8_nadir_p2_k4_obo7 \
s8_nadir_p3_k4 k8_vsat_p3_k4 s8_nadir_soft_k4 s8_nadir_p2_k2 s8_nadir_p2_k7 s8_mid_p2_k4 \
s8_fixed_p2_k4 s8_nadir_p2_k4_free s8_fixed_p2_k4_free s16_nadir_p2_k4"}
STAGES_AFTER=${STAGES_AFTER:-"limits pattern robustness"}
LATE_STAGES=${LATE_STAGES:-"b1 cfr"}
PUSH=${PUSH:-1}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1"

mkdir -p "$OUT"
LOG="$OUT/rerun.log"
exec 9> /tmp/c3_rerun.lock
flock -n 9 || { echo "$(date -u +%FT%TZ) another rerun holds the lock" >> "$LOG"; exit 1; }
BRANCH=$(git rev-parse --abbrev-ref HEAD)

save() { # commit, and push, what is new under $OUT
    git add -A -- "$OUT" 2> /dev/null || return 0
    git diff --cached --quiet -- "$OUT" && return 0
    git commit -q -m "C3 rerun: $1" ${COMMIT_TRAILER:+-m "$COMMIT_TRAILER"} -- "$OUT" || return 0
    [ "$PUSH" = 1 ] || return 0
    for wait in 2 4 8 16; do
        git push -q -u origin "$BRANCH" 2>> "$LOG" && return 0
        sleep "$wait"
    done
    echo "$(date -u +%FT%TZ) push failed; the commit stays local" >> "$LOG"
}

stage() { # label, then the arguments of the experiment script
    local label=$1
    shift
    echo "$(date -u +%FT%TZ) start $label (code $(git rev-parse --short HEAD))" >> "$LOG"
    "$PY" scripts/c3_experiments.py "$@" --workers "$WORKERS" --out "$OUT" >> "$LOG" 2>&1
    local status=$?
    echo "$(date -u +%FT%TZ) end $label, exit $status" >> "$LOG"
    [ "$status" = 0 ] || FAILED="$FAILED [$label: exit $status]"
    save "$label"
}
FAILED=""

# the saver gives up the lock, so that a timer left behind cannot block the next start
(
    exec 9>&-
    while sleep 600; do save "points so far"; done
) &
SAVER=$!
trap 'pkill -P $SAVER 2> /dev/null; kill $SAVER 2> /dev/null' EXIT INT TERM

n=0
for front in $FRONTS; do
    stage "front $front" fronts --only "$front"
    n=$((n + 1))
    if [ "$n" = 2 ]; then
        for s in $STAGES_AFTER; do stage "$s" "$s"; done
    fi
done
for s in $LATE_STAGES; do stage "$s" "$s"; done
for front in $FRONTS; do
    [ -s "$OUT/front_$front.json" ] || FAILED="$FAILED [front_$front.json missing]"
done
for s in $STAGES_AFTER $LATE_STAGES; do
    case $s in
        b1) f=b1_per_element.json ;;
        cfr) continue ;; # written into the files of the fronts
        *) f=$s.json ;;
    esac
    [ -s "$OUT/$f" ] || FAILED="$FAILED [$f missing]"
done
if [ -n "$FAILED" ]; then
    echo "$(date -u +%FT%TZ) stages ended, not complete:$FAILED" >> "$LOG"
    save "stages ended, not complete"
    exit 1
fi
echo "$(date -u +%FT%TZ) all stages done" >> "$LOG"
save "all stages done"
