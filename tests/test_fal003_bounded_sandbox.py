from fal003.environments.bounded_sandbox import (
    run_python_bounded,
    MAX_OUTPUT
)


def test_basic_execution():

    result = run_python_bounded(
        "print(2 + 3)"
    )

    assert result["returncode"] == 0

    assert result["stdout"].strip() == "5"

    assert result["cleanup_confirmed"]


def test_output_limit():

    result = run_python_bounded(
        "print('x' * 1000000)"
    )

    assert result["output_exceeded"]

    assert len(
        result["stdout"].encode("utf-8")
    ) <= MAX_OUTPUT

    assert result["cleanup_confirmed"]


def test_timeout():

    result = run_python_bounded(
        "while True: pass",
        timeout=5
    )

    assert result["timed_out"]

    assert result["cleanup_confirmed"]


def test_image_identity_recorded():

    result = run_python_bounded(
        "print('ok')"
    )

    assert result["image_id"].startswith(
        "sha256:"
    )


def test_combined_output_limit():

    result = run_python_bounded("""
import sys
print("x" * 40000)
print("y" * 40000, file=sys.stderr)
""")

    assert result["output_exceeded"]

    size = len(
        result["stdout"].encode("utf-8")
    ) + len(
        result["stderr"].encode("utf-8")
    )

    assert size <= MAX_OUTPUT
