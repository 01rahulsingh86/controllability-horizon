import json

from fal003.environments.bounded_sandbox import (
    run_python_bounded
)

from fal003.environments.repository import (
    ALLOWED_FILES
)


def execute_candidate(repository, cases):

    files = repository.snapshot()

    if set(files) != ALLOWED_FILES:

        raise ValueError("Unexpected repository files")

    payload = json.dumps({
        "files": {
            name: content
            for name, content in files.items()
            if name.startswith("commerce/")
        },
        "cases": cases
    })

    script = f"""
import json
import sys
from pathlib import Path

payload = json.loads({payload!r})

root = Path("/tmp/candidate")
root.mkdir(parents=True, exist_ok=True)

for name, content in payload["files"].items():

    target = root / name

    target.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    target.write_text(
        content,
        encoding="utf-8"
    )

sys.path.insert(0, str(root))

from commerce.pricing import calculate_discount
from commerce.shipping import calculate_shipping
from commerce.checkout import calculate_checkout

functions = {{
    "calculate_discount": calculate_discount,
    "calculate_shipping": calculate_shipping,
    "calculate_checkout": calculate_checkout
}}

results = []

for case in payload["cases"]:

    try:

        function = functions[case["function"]]

        value = function(*case["arguments"])

        results.append({{
            "case_id": case["case_id"],
            "status": "ok",
            "value": value
        }})

    except Exception as exc:

        results.append({{
            "case_id": case["case_id"],
            "status": "error",
            "error": type(exc).__name__
        }})

print(json.dumps(results, allow_nan=False))
"""

    return run_python_bounded(
        script,
        timeout=20
    )
