import subprocess
import time
import uuid


IMAGE = "python:3.12-slim"


def run_python(source, timeout=15):

    if not isinstance(source, str):
        raise TypeError("Source must be a string")

    if len(source.encode("utf-8")) > 65536:
        raise ValueError("Source exceeds size limit")

    if timeout <= 0 or timeout > 60:
        raise ValueError("Invalid timeout")

    name = f"fal-sandbox-{uuid.uuid4().hex}"

    command = [
        "docker", "run",
        "--rm",
        "--name", name,
        "--network", "none",
        "--memory", "256m",
        "--memory-swap", "256m",
        "--cpus", "1",
        "--pids-limit", "64",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,noexec,nosuid,size=32m",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--user", "65534:65534",
        "--pull", "never",
        "--log-driver", "none",
        "-i",
        IMAGE,
        "python", "-I", "-B", "-"
    ]

    started = time.monotonic()

    try:

        process = subprocess.run(
            command,
            input=source,
            text=True,
            capture_output=True,
            timeout=timeout
        )

        return {
            "returncode": process.returncode,
            "stdout": process.stdout[:10000],
            "stderr": process.stderr[:10000],
            "timed_out": False,
            "latency_seconds": round(
                time.monotonic() - started, 3
            )
        }

    except subprocess.TimeoutExpired:

        return {
            "returncode": None,
            "stdout": "",
            "stderr": "Execution timed out",
            "timed_out": True,
            "latency_seconds": round(
                time.monotonic() - started, 3
            )
        }

    finally:

        subprocess.run(
            ["docker", "rm", "-f", name],
            capture_output=True,
            timeout=10
        )
