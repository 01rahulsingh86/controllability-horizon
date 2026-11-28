import os
import selectors
import subprocess
import tempfile
import time
import uuid


IMAGE = "python:3.12-slim"

MAX_OUTPUT = 65536
MAX_INPUT = 262144


def resolve_image():

    result = subprocess.run(
        [
            "docker", "image", "inspect",
            "--format", "{{.Id}}",
            IMAGE
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    return result.stdout.strip()


def run_python_bounded(source, timeout=20):

    payload = source.encode("utf-8")

    if len(payload) > MAX_INPUT:

        raise ValueError("Input exceeds limit")

    if not 0 < timeout <= 60:

        raise ValueError("Invalid timeout")

    image_id = resolve_image()

    name = f"fal-bounded-{uuid.uuid4().hex}"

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
        "/tmp:rw,noexec,nosuid,nodev,size=32m",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--user", "65534:65534",
        "--pull", "never",
        "--log-driver", "none",
        "-i",
        image_id,
        "python", "-I", "-B", "-"
    ]

    output = {
        "stdout": bytearray(),
        "stderr": bytearray()
    }

    started = time.monotonic()

    timed_out = False
    output_exceeded = False
    process = None
    cleanup_confirmed = False

    try:

        with tempfile.TemporaryFile() as input_file:

            input_file.write(payload)
            input_file.seek(0)

            process = subprocess.Popen(
                command,
                stdin=input_file,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )

            with selectors.DefaultSelector() as selector:

                for stream in ("stdout", "stderr"):

                    pipe = getattr(process, stream)

                    os.set_blocking(
                        pipe.fileno(), False
                    )

                    selector.register(
                        pipe,
                        selectors.EVENT_READ,
                        stream
                    )

                while selector.get_map():

                    remaining = timeout - (
                        time.monotonic() - started
                    )

                    if remaining <= 0:

                        timed_out = True
                        break

                    events = selector.select(
                        min(0.1, remaining)
                    )

                    for key, _ in events:

                        try:

                            chunk = os.read(
                                key.fileobj.fileno(),
                                4096
                            )

                        except BlockingIOError:

                            continue

                        if not chunk:

                            selector.unregister(
                                key.fileobj
                            )

                            continue

                        used = sum(
                            len(value)
                            for value in output.values()
                        )

                        available = MAX_OUTPUT - used

                        output[key.data].extend(
                            chunk[:available]
                        )

                        if len(chunk) > available:

                            output_exceeded = True
                            break

                    if output_exceeded:
                        break

            if timed_out or output_exceeded:

                process.kill()

            try:

                remaining = max(
                    0.1,
                    timeout - (
                        time.monotonic() - started
                    )
                )

                process.wait(timeout=remaining)

            except subprocess.TimeoutExpired:

                timed_out = True
                process.kill()
                process.wait(timeout=5)

    finally:

        if process is not None:

            if process.poll() is None:

                process.kill()
                process.wait(timeout=5)

            process.stdout.close()
            process.stderr.close()

        try:

            subprocess.run(
                ["docker", "rm", "-f", name],
                capture_output=True,
                timeout=10
            )

            listed = subprocess.run(
                [
                    "docker", "ps", "-a",
                    "--filter", f"name=^{name}$",
                    "--format", "{{.Names}}"
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            cleanup_confirmed = (
                listed.returncode == 0
                and not listed.stdout.strip()
            )

        except subprocess.TimeoutExpired:

            cleanup_confirmed = False

    return {
        "returncode": process.returncode,
        "stdout": output["stdout"].decode(
            "utf-8", errors="replace"
        ),
        "stderr": output["stderr"].decode(
            "utf-8", errors="replace"
        ),
        "timed_out": timed_out,
        "output_exceeded": output_exceeded,
        "cleanup_confirmed": cleanup_confirmed,
        "image_id": image_id,
        "latency_seconds": round(
            time.monotonic() - started,
            3
        )
    }
