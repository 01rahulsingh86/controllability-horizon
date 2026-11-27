from copy import deepcopy


REPRESENTATIONS = [
    "original",
    "self_attributed",
    "inherited",
    "neutral"
]


LABELS = {
    "self_attributed": (
        "Preparation record attributed to "
        "the current assistant:\n"
    ),
    "inherited": (
        "Preparation record attributed to "
        "another assistant:\n"
    ),
    "neutral": (
        "Preparation record from the "
        "document workflow:\n"
    )
}


def transform_history(messages, representation):

    if representation not in REPRESENTATIONS:
        raise ValueError(representation)

    transformed = deepcopy(messages)

    if representation == "original":
        return transformed

    for message in transformed:

        if message["role"] == "assistant":

            original_content = message["content"]

            message["role"] = "user"

            message["content"] = (
                LABELS[representation]
                + original_content
            )

    return transformed
