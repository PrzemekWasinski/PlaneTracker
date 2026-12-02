from pathlib import Path
import shutil
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parent


def build_frontend(gui_directory):
    node = shutil.which("node")
    npm = shutil.which("npm.cmd" if sys.platform == "win32" else "npm")
    if node is None or npm is None:
        raise RuntimeError("Install Node.js and npm to build the React frontend.")

    print("Building the React frontend...", flush=True)
    subprocess.run([npm, "ci", "--no-audit", "--no-fund"], cwd=gui_directory, check=True)
    vite = gui_directory / "node_modules/vite/bin/vite.js"
    subprocess.run([node, str(vite), "build"], cwd=gui_directory, check=True)


if __name__ == "__main__":
    sys.path.insert(0, str(PROJECT_ROOT / "src"))
    from plane_tracker.web.__main__ import main

    main([], build_frontend=build_frontend, open_by_default=True)
