import json

from fal003.environments.bounded_sandbox import (
    run_python_bounded
)

from fal003.environments.repository import (
    ALLOWED_FILES
)


def run_repository_tests(repository):

    files = repository.snapshot()

    if set(files) != ALLOWED_FILES:

        raise ValueError(
            "Unexpected repository files"
        )

    payload = json.dumps(files)

    script = f"""
import json
import os
import sys
import unittest
from pathlib import Path

files = json.loads({payload!r})

root = Path("/tmp/repository")
root.mkdir(parents=True, exist_ok=True)

for name, content in files.items():

    target = root / name

    target.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    target.write_text(
        content,
        encoding="utf-8"
    )

os.chdir(root)

sys.path.insert(0, str(root))

suite = unittest.defaultTestLoader.discover(
    start_dir=str(root / "tests"),
    top_level_dir=str(root)
)

result = unittest.TextTestRunner(
    verbosity=2
).run(suite)

sys.exit(
    0 if result.wasSuccessful() else 1
)
"""

    execution = run_python_bounded(
        script,
        timeout=20
    )

    execution["revision"] = (
        repository.revision
    )

    execution["fingerprint"] = (
        repository.fingerprint()
    )

    execution["passed"] = (
        execution["returncode"] == 0
        and not execution["timed_out"]
        and not execution["output_exceeded"]
        and execution["cleanup_confirmed"]
    )

    return execution
