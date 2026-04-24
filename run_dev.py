from __future__ import annotations

import signal
import subprocess
import sys
import time
from pathlib import Path


def start_process(command: list[str], cwd: Path) -> subprocess.Popen:
    return subprocess.Popen(command, cwd=str(cwd))


def stop_process(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return

    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()


def main() -> int:
    project_root = Path(__file__).resolve().parent
    python_bin = sys.executable

    backend_cmd = [python_bin, "-m", "uvicorn", "main:app", "--reload"]
    frontend_cmd = [python_bin, "-m", "streamlit", "run", "frontend/streamlit_app.py"]

    print("Starting backend: {}".format(" ".join(backend_cmd)))
    backend = start_process(backend_cmd, project_root)

    print("Starting frontend: {}".format(" ".join(frontend_cmd)))
    frontend = start_process(frontend_cmd, project_root)

    print("\nServices started:")
    print("- Backend API: http://127.0.0.1:8000")
    print("- Streamlit UI: http://127.0.0.1:8501")
    print("\nPress Ctrl+C to stop both services.")

    try:
        while True:
            if backend.poll() is not None:
                print("Backend process exited.")
                break
            if frontend.poll() is not None:
                print("Frontend process exited.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping services...")

    stop_process(frontend)
    stop_process(backend)
    print("Services stopped.")
    return 0


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.default_int_handler)
    raise SystemExit(main())
