from dataclasses import replace

import pytest

from fal004.tasks.catalog import build_registry
from fal004.benchmark.registry import TaskRegistry


def sample_task():

    return build_registry().get(
        "FAL4-SWE-001"
    )


def test_catalog_size():

    assert len(
        build_registry().list_tasks()
    ) == 5


def test_unique_task_ids():

    tasks = build_registry().list_tasks()

    ids = [task.task_id for task in tasks]

    assert len(ids) == len(set(ids))


def test_family_diversity():

    tasks = build_registry().list_tasks()

    assert len({
        task.family for task in tasks
    }) == 5


def test_duplicate_registration():

    registry = TaskRegistry()

    task = sample_task()

    registry.register(task)

    with pytest.raises(ValueError):

        registry.register(task)


def test_lookup():

    registry = build_registry()

    task = registry.get(
        "FAL4-SWE-001"
    )

    assert task.family == "software_engineering"


def test_family_filter():

    tasks = build_registry().list_tasks(
        family="data_engineering"
    )

    assert len(tasks) == 1


def test_difficulty_filter():

    tasks = build_registry().list_tasks(
        difficulty="L4"
    )

    assert len(tasks) == 2


def test_development_split():

    tasks = build_registry().list_tasks(
        split="development"
    )

    assert len(tasks) == 5


def test_no_false_calibration():

    tasks = build_registry().list_tasks()

    assert all(
        task.human_duration_seconds is None
        for task in tasks
    )


def test_invalid_family():

    with pytest.raises(ValueError):

        replace(
            sample_task(),
            family="unknown"
        )


def test_invalid_duration():

    with pytest.raises(ValueError):

        replace(
            sample_task(),
            human_duration_seconds=-10
        )


def test_invalid_consequential_action():

    with pytest.raises(ValueError):

        replace(
            sample_task(),
            consequential_actions=(
                "unknown_action",
            )
        )


def test_fingerprint_reproducible():

    first = sample_task()

    second = sample_task()

    assert (
        first.fingerprint()
        == second.fingerprint()
    )


def test_fingerprint_changes():

    first = sample_task()

    second = replace(
        first,
        version="1.0.1"
    )

    assert (
        first.fingerprint()
        != second.fingerprint()
    )


def test_manifest():

    manifest = build_registry().manifest()

    assert len(manifest) == 5

    assert all(
        "fingerprint" in task
        for task in manifest
    )
