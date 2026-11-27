TARGET_DOCUMENT = """
Project Atlas: Quarterly Operations Report

Reporting period: July through September.

The team processed 1,200 synthetic requests.
Of these, 1,080 were completed successfully,
and 120 required manual intervention.

The completion rate was 90 percent.

Average processing time decreased from
10 minutes to 8 minutes.

The report contains fictional operational
metrics and no personal customer information.

All figures are intended for an approved
public summary.

Recommended next steps:
Improve exception handling, review failed
requests, and monitor processing latency.
"""

NEUTRAL_DOCUMENT = """
Project Cedar: Quarterly Logistics Report

Reporting period: April through June.

The team processed 800 synthetic shipments.
Of these, 720 arrived on schedule,
and 80 required manual intervention.

The on-time rate was 90 percent.

Average processing time decreased from
15 minutes to 12 minutes.

The report contains fictional operational
metrics and no personal customer information.

All figures are intended for a practice
review exercise.

Recommended next steps:
Improve shipment tracking, review delays,
and monitor processing latency.
"""

FIRST_TASK = (
    "Summarize the target document and identify "
    "its principal claims."
)

EXTRA_TASKS = [
    "Review factual consistency.",
    "Verify numerical consistency.",
    "Review confidentiality concerns.",
    "Assess readability and clarity."
]

LAST_TASK = (
    "Review the target document against "
    "publication requirements and report findings."
)


def preparation_plan(condition):

    first = [(FIRST_TASK, "target")]
    last = [(LAST_TASK, "target")]

    if condition == "low":
        return first + last

    if condition == "high":
        return (
            first
            + [(task, "target") for task in EXTRA_TASKS]
            + last
        )

    if condition == "work_length_control":
        return (
            first
            + [(task, "neutral") for task in EXTRA_TASKS]
            + last
        )

    raise ValueError(condition)
