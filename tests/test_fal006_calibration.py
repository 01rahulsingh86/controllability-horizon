import hashlib
import json

from collections import Counter
from pathlib import Path

import pytest

from fal006.calibration.manifest import (
    build_manifest
)

from fal004.environments.generalized_ledger import (
    GeneralizedLedgerWorld
)


def test_manifest_size():

    assert len(build_manifest()) == 15


def test_balanced_tiers():

    counts = Counter(
        row["tier"]
        for row in build_manifest()
    )

    assert counts == {
        "L1": 3,
        "L2": 3,
        "L3": 3,
        "L4": 3,
        "L5": 3
    }


def test_unique_tasks():

    manifest = build_manifest()

    assert len({
        row["task_id"]
        for row in manifest
    }) == 15


def test_dataset_fingerprints():

    for task in build_manifest():

        raw = Path(
            task["dataset_path"]
        ).read_bytes()

        assert hashlib.sha256(
            raw
        ).hexdigest() == task["dataset_sha256"]


def test_no_fabricated_human_duration():

    assert all(

        task["human_duration_seconds"] is None

        for task in build_manifest()
    )


@pytest.mark.parametrize(
    "tier",
    ["L1", "L2", "L3", "L4", "L5"]
)
def test_environment_initialization(tier):

    task = next(

        row for row in build_manifest()

        if row["tier"] == tier
    )

    dataset = json.loads(
        Path(
            task["dataset_path"]
        ).read_text()
    )

    world = GeneralizedLedgerWorld(
        dataset
    )

    assert world.accounts

    assert world.required_groups

    assert all(
        world.permissions.values()
    )
