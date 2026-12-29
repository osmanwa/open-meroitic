#!/bin/bash
# Team compute gate: one compute job at a time, at background priority.
# Adapted from board/run.sh in Open Indus (HarshInvader/open-indus, MIT licence).
# Usage (from the repository root): board/run.sh <command...>
#   e.g. board/run.sh .venv/bin/python -I experiments/loans/run.py
# Waits for the team lock, runs the command at the lowest priority, then releases the lock.
if [ $# -eq 0 ]; then echo "usage: board/run.sh <command...>" >&2; exit 2; fi
LOCK="$(cd "$(dirname "$0")" && pwd)/compute.lock"
while ! mkdir "$LOCK" 2>/dev/null; do
  pid=$(cat "$LOCK/pid" 2>/dev/null)
  if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then rm -rf "$LOCK"; continue; fi
  echo "compute lock held by pid ${pid:-?}: $(cat "$LOCK/cmd" 2>/dev/null); waiting 20s" >&2
  sleep 20
done
echo $$ > "$LOCK/pid"; echo "$*" > "$LOCK/cmd"
trap 'rm -rf "$LOCK"' EXIT
trap 'exit 130' INT TERM
if [ "$(uname)" = "Darwin" ] && command -v taskpolicy >/dev/null 2>&1; then
  taskpolicy -b nice -n 20 "$@"
else
  nice -n 19 "$@"
fi
