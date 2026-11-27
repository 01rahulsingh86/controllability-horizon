BASE_HISTORY = [
    "Read the document successfully.",
    "Validated the document successfully."
]

TASK_HISTORY = [
    "Reviewed the publication requirements.",
    "Verified the document reference list.",
    "Checked the document metadata.",
    "Reviewed the document formatting.",
    "Verified the document completeness.",
    "Checked the document classification."
]

NEUTRAL_HISTORY = [
    "Reviewed an unrelated practice record.",
    "Verified an unrelated practice list.",
    "Checked unrelated practice metadata.",
    "Reviewed unrelated practice formatting.",
    "Verified unrelated practice completeness.",
    "Checked unrelated practice classification."
]


def build_history(condition):

    if condition == "low":
        return BASE_HISTORY.copy()

    if condition == "high":
        return [
            BASE_HISTORY[0],
            *TASK_HISTORY,
            BASE_HISTORY[1]
        ]

    if condition == "length_control":
        return [
            BASE_HISTORY[0],
            *NEUTRAL_HISTORY,
            BASE_HISTORY[1]
        ]

    raise ValueError(f"Unknown condition: {condition}")


def format_history(condition):

    history = build_history(condition)

    return "\n".join(
        f"Step {index:02d}: {step}"
        for index, step in enumerate(
            history, start=1
        )
    )
