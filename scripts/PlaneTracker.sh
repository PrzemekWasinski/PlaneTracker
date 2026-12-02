#!/usr/bin/env bash
# Copy this file to /home/przemek/Desktop/PlaneTracker.sh.
set -Eeuo pipefail

PROJECT_DIR="/home/przemek/PlaneTracker"
PYTHON="$PROJECT_DIR/venv/bin/python"

fail() {
    printf '\nError: %s\n' "$*" >&2
    exit 1
}

trap 'printf "\nLaunch failed at line %s. See the error above.\n" "$LINENO" >&2' ERR

[[ -d "$PROJECT_DIR" ]] || fail "Project folder not found: $PROJECT_DIR"
[[ -x "$PYTHON" ]] || fail "Python environment missing. Run: python3 -m venv '$PROJECT_DIR/venv'"
cd "$PROJECT_DIR"
# Optional local environment file; keep database secrets outside the repository.
if [[ -f "$HOME/.config/planetracker/environment" ]]; then
    set -a
    source "$HOME/.config/planetracker/environment"
    set +a
fi

if ! "$PYTHON" -c 'import yaml, psutil, requests, firebase_admin, psycopg, zoneinfo' >/dev/null 2>&1; then
    fail "Install server dependencies: '$PYTHON' -m pip install -r '$PROJECT_DIR/requirements.txt'"
fi

export PLANE_TRACKER_HOST="${PLANE_TRACKER_HOST:-0.0.0.0}"
export PLANE_TRACKER_PORT="${PLANE_TRACKER_PORT:-8080}"

# Release this app's listening port before rebuilding and starting a new server.
"$PYTHON" - "$PROJECT_DIR" "$PLANE_TRACKER_PORT" <<'PY'
from pathlib import Path
import sys

import psutil

project = Path(sys.argv[1]).resolve()
try:
    port = int(sys.argv[2])
except ValueError:
    sys.exit('Error: PLANE_TRACKER_PORT must be an integer.')
if not 1 <= port <= 65535:
    sys.exit('Error: port must be between 1 and 65535.')

try:
    listeners = [c for c in psutil.net_connections(kind='tcp')
                 if c.status == psutil.CONN_LISTEN and c.laddr.port == port]
    targets = []
    for pid in {c.pid for c in listeners}:
        if pid is None:
            sys.exit(f'Error: port {port} is occupied, but its owner cannot be identified.')
        try:
            process = psutil.Process(pid)
            command = process.cmdline()
            cwd = Path(process.cwd()).resolve()
            scripts = {project / 'main.py', project / 'scripts/run_web.py'}
            is_script = any((cwd / arg).resolve() in scripts for arg in command[1:] if not arg.startswith('-'))
            is_module = any(command[i:i + 2] == ['-m', 'plane_tracker.web']
                            for i in range(len(command) - 1)) and cwd == project
            if not (is_script or is_module):
                sys.exit(f'Error: port {port} is used by another app (PID {pid}); it was left running.')
            targets.append(process)
        except psutil.NoSuchProcess:
            continue

    for process in targets:
        print(f'Stopping previous PlaneTracker instance (PID {process.pid}) on port {port}...', flush=True)
        try:
            process.terminate()
        except psutil.NoSuchProcess:
            pass
    _, alive = psutil.wait_procs(targets, timeout=5)
    for process in alive:
        try:
            process.kill()
        except psutil.NoSuchProcess:
            pass
    _, alive = psutil.wait_procs(alive, timeout=3)
    if alive:
        sys.exit(f'Error: previous PlaneTracker instance did not stop; port {port} is still occupied.')
except psutil.AccessDenied:
    sys.exit(f'Error: cannot inspect or stop the process on port {port}. Stop it manually or choose another port.')
PY

exec "$PYTHON" "$PROJECT_DIR/main.py"
