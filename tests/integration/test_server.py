import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

FIXTURES = Path(__file__).parent.parent / "fixtures"


def test_server_spinup_openapi() -> None:
    proc = subprocess.Popen(
        [sys.executable, "-m", "mockserv", "start", str(FIXTURES / "petstore.yaml"), "--port", "18765"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(1)
    try:
        with urlopen("http://localhost:18765/pets") as resp:
            assert resp.status == 200
            data = json.loads(resp.read())
            assert isinstance(data, list)
            assert data[0]["name"] == "Fluffy"
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def test_server_json_schema() -> None:
    proc = subprocess.Popen(
        [sys.executable, "-m", "mockserv", "start", str(FIXTURES / "user.json"), "--port", "18766"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(1)
    try:
        with urlopen("http://localhost:18766/user") as resp:
            assert resp.status == 200
            data = json.loads(resp.read())
            assert isinstance(data, dict)
            assert data["id"] == 42
        with urlopen("http://localhost:18766/user/123") as resp:
            assert resp.status == 200
            data = json.loads(resp.read())
            assert data["id"] == 42
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def test_server_404() -> None:
    proc = subprocess.Popen(
        [sys.executable, "-m", "mockserv", "start", str(FIXTURES / "petstore.yaml"), "--port", "18767"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    time.sleep(1)
    try:
        with pytest.raises(HTTPError):
            urlopen("http://localhost:18767/unknown")
    finally:
        proc.terminate()
        proc.wait(timeout=5)
