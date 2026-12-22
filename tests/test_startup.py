"""
The server must start with the commands the documentation gives
"""

import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize("command, directory", [
    (["main.py"], ROOT / "backend"),
    (["backend/main.py"], ROOT),
])
def test_script_finds_project_packages(command, directory):
    """Importing the entry point as a script does not need PYTHONPATH"""
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    code = f"import runpy; runpy.run_path({command[0]!r}, run_name='entry_point')"
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=directory, env=env, capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stderr


def test_server_answers_when_started_from_backend_directory():
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", str(port)],
        cwd=ROOT / "backend", env=env,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(120):
            assert server.poll() is None, "the server stopped while starting"
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health") as response:
                    assert response.status == 200
                    return
            except OSError:
                time.sleep(0.5)
        pytest.fail("the server did not answer")
    finally:
        server.terminate()
        server.wait(timeout=20)
