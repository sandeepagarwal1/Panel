# run_apps.py

# this py is because we are only running home py from terminal and we want other py's to run as well
# so this py with this code causes other py to run ib backend

import subprocess
import sys
from pathlib import Path

# Run this file from the project root
ROOT = Path(__file__).resolve().parents[1]

# Map each "slug" to the file path (relative to ROOT) and its port
APPS = {
    # "home": {
    # "path": ROOT / "home.py",
    # "port": 5006,
    # },
    "Smoothing_And_Anomaly_detection": {
        "path": ROOT / "pages" / "Smoothing_And_Anomaly_detection.py",
        "port": 5007,
    },
    "Forecasting2": {
        "path": ROOT / "pages" / "Forecasting2.py",
        "port": 5008,
    },
    "Transformation_Projects": {
        "path": ROOT / "pages" / "Transformation_Projects.py",
        "port": 5009,
    },
    "Daily_Interval_Forecast": {
        "path": ROOT / "pages" / "Daily_Interval_Forecast.py",
        "port": 5010,
    },
}

procs = []
try:
    for slug, cfg in APPS.items():
        app_path = cfg["path"]
        port = str(cfg["port"])
        if not app_path.exists():
            print(f"[ERROR] Not found: {app_path}")
            continue

        cmd = ["panel", "serve", str(app_path), "--port", port, "--autoreload"]
        print(f"[STARTING] {slug} -> {app_path} @ http://localhost:{port}")
        procs.append(subprocess.Popen(cmd, cwd=str(ROOT)))
    print("[INFO] ALL apps launched. Press Ctrl+C to stop.")

    # Wait for child processes (keep parent alive)
    for p in procs:
        p.wait()

except KeyboardInterrupt:
    print("\n[STOPPING] Terminating apps...")
    for p in procs:
        p.terminate()
    sys.exit(0)