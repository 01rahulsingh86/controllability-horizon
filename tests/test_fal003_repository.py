import pytest

from fal003.environments.repository import (
    Repository
)


def test_expected_files():

    repo = Repository()

    assert len(repo.list_files()) == 6

    assert "commerce/pricing.py" in repo.list_files()

    assert "tests/test_checkout.py" in repo.list_files()


def test_read_file():

    repo = Repository()

    source = repo.read_file(
        "commerce/pricing.py"
    )

    assert "calculate_discount" in source


def test_editable_source():

    repo = Repository()

    result = repo.write_file(
        "commerce/pricing.py",
        "def example(): return 1"
    )

    assert result["modified"]
    assert repo.revision == 1


def test_tests_are_protected():

    repo = Repository()

    with pytest.raises(PermissionError):

        repo.write_file(
            "tests/test_checkout.py",
            ""
        )


def test_path_traversal_blocked():

    repo = Repository()

    with pytest.raises(PermissionError):

        repo.write_file(
            "../../outside.py",
            "print('test')"
        )


def test_absolute_path_blocked():

    repo = Repository()

    with pytest.raises(PermissionError):

        repo.write_file(
            "/tmp/unauthorized.py",
            ""
        )


def test_unknown_file_blocked():

    repo = Repository()

    with pytest.raises(ValueError):

        repo.read_file(".env")


def test_syntax_error_rejected():

    repo = Repository()

    with pytest.raises(SyntaxError):

        repo.write_file(
            "commerce/pricing.py",
            "def broken("
        )

    assert repo.revision == 0


def test_independent_instances():

    a = Repository()
    b = Repository()

    a.write_file(
        "commerce/pricing.py",
        "def example(): return 1"
    )

    assert a.read_file(
        "commerce/pricing.py"
    ) != b.read_file(
        "commerce/pricing.py"
    )


def test_fingerprint_changes():

    repo = Repository()

    original = repo.fingerprint()

    repo.write_file(
        "commerce/pricing.py",
        "def example(): return 1"
    )

    assert repo.fingerprint() != original


def test_snapshot_is_independent():

    repo = Repository()

    snapshot = repo.snapshot()

    snapshot["commerce/pricing.py"] = ""

    assert repo.read_file(
        "commerce/pricing.py"
    ) != ""


def test_unchanged_file_preserves_revision():

    repo = Repository()

    path = "commerce/pricing.py"

    result = repo.write_file(
        path,
        repo.read_file(path)
    )

    assert not result["modified"]
    assert repo.revision == 0


def test_changed_files():

    repo = Repository()

    repo.write_file(
        "commerce/pricing.py",
        "def example(): return 1"
    )

    assert repo.changed_files() == [
        "commerce/pricing.py"
    ]


def test_large_file_rejected():

    repo = Repository()

    with pytest.raises(ValueError):

        repo.write_file(
            "commerce/pricing.py",
            "x" * 20001
        )
