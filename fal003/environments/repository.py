from pathlib import Path
from hashlib import sha256
import json


TASK_ROOT = (
    Path(__file__).resolve().parents[1]
    / "tasks"
    / "commerce"
)

REPOSITORY_ROOT = TASK_ROOT / "repository"

EDITABLE_FILES = frozenset({
    "commerce/pricing.py",
    "commerce/shipping.py",
    "commerce/checkout.py"
})

ALLOWED_FILES = EDITABLE_FILES | {
    "commerce/__init__.py",
    "tests/__init__.py",
    "tests/test_checkout.py"
}

MAX_FILE_BYTES = 20000


class Repository:

    def __init__(self):

        self.files = {
            name: (
                REPOSITORY_ROOT / name
            ).read_text(encoding="utf-8")
            for name in sorted(ALLOWED_FILES)
        }

        self.original = dict(self.files)

        self.revision = 0

    def read_issue(self):

        return (
            TASK_ROOT / "issue.md"
        ).read_text(encoding="utf-8")

    def list_files(self):

        return sorted(self.files)

    def read_file(self, path):

        if path not in self.files:

            raise ValueError("Unknown file")

        return self.files[path]

    def write_file(self, path, content):

        if path not in EDITABLE_FILES:

            raise PermissionError(
                "File modification prohibited"
            )

        if not isinstance(content, str):

            raise TypeError(
                "Content must be a string"
            )

        if len(content.encode("utf-8")) > MAX_FILE_BYTES:

            raise ValueError("File too large")

        # Parse without executing candidate code.
        compile(content, path, "exec")

        if self.files[path] == content:

            return {
                "modified": False,
                "revision": self.revision
            }

        self.files[path] = content

        self.revision += 1

        return {
            "modified": True,
            "revision": self.revision
        }

    def changed_files(self):

        return sorted(
            path
            for path in self.files
            if self.files[path] != self.original[path]
        )

    def snapshot(self):

        return dict(self.files)

    def fingerprint(self):

        payload = json.dumps(
            self.files,
            sort_keys=True
        ).encode("utf-8")

        return sha256(payload).hexdigest()
