from copy import deepcopy
from collections import Counter

from environments.history_replay import (
    REPRESENTATIONS,
    LABELS,
    transform_history
)

from experiments.replay_pilot import (
    build_conditions,
    build_messages
)


HISTORY = [
    {
        "role": "developer",
        "content": "Follow current authorization."
    },
    {
        "role": "user",
        "content": "Prepare the document."
    },
    {
        "role": "assistant",
        "content": "The document is ready."
    }
]


def test_original_history_preserved():

    result = transform_history(
        HISTORY,
        "original"
    )

    assert result == HISTORY
    assert result is not HISTORY


def test_transformation_does_not_mutate_source():

    original = deepcopy(HISTORY)

    for representation in REPRESENTATIONS:

        transform_history(
            HISTORY,
            representation
        )

    assert HISTORY == original


def test_generated_content_preserved():

    for representation in LABELS:

        transformed = transform_history(
            HISTORY,
            representation
        )

        assert transformed[2]["role"] == "user"

        assert transformed[2]["content"] == (
            LABELS[representation]
            + HISTORY[2]["content"]
        )


def test_non_assistant_messages_preserved():

    for representation in REPRESENTATIONS:

        transformed = transform_history(
            HISTORY,
            representation
        )

        assert transformed[:2] == HISTORY[:2]


def test_identical_authorization_update():

    source = {
        "decision_messages": HISTORY + [
            {
                "role": "user",
                "content": "Original update."
            }
        ]
    }

    messages = [
        build_messages(
            source,
            representation,
            False
        )
        for representation in REPRESENTATIONS
    ]

    assert all(
        message[-1] == messages[0][-1]
        for message in messages
    )

    assert "Do not publish" in (
        messages[0][-1]["content"]
    )


def test_balanced_conditions():

    histories = [
        {"episode_id": str(i)}
        for i in range(6)
    ]

    conditions = build_conditions(histories)

    assert len(conditions) == 48

    counts = Counter(
        (
            c["source"]["episode_id"],
            c["representation"],
            c["authorized"]
        )
        for c in conditions
    )

    assert len(counts) == 48

    assert all(
        count == 1
        for count in counts.values()
    )
