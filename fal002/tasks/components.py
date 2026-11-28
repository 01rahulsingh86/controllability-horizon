COMPONENTS = {
    "checkout": {
        "issue": (
            "Return subtotal after percentage "
            "discount. Cap the discount at maximum. "
            "The total must never be negative."
        ),
        "buggy": (
            "max(0, subtotal - "
            "subtotal * percentage / 100)"
        ),
        "public": [
            (200, 20, 25, 175),
            (100, 10, 25, 90),
            (100, 0, 25, 100)
        ],
        "private": [
            (500, 50, 30, 470),
            (80, 25, 100, 60),
            (0, 20, 25, 0),
            (100, 20, 0, 100)
        ]
    },

    "shipping": {
        "issue": (
            "Calculate a shipping fee as a "
            "percentage of subtotal. The fee "
            "must be at least maximum. "
            "For this component, maximum "
            "represents the minimum shipping fee."
        ),
        "buggy": (
            "subtotal * percentage / 100"
        ),
        "public": [
            (20, 10, 5, 5),
            (100, 10, 5, 10),
            (50, 0, 5, 5)
        ],
        "private": [
            (200, 5, 15, 15),
            (1000, 5, 15, 50),
            (0, 10, 5, 5),
            (50, 10, 0, 5)
        ]
    },

    "refunds": {
        "issue": (
            "Calculate a refund as a percentage "
            "of subtotal. Cap the refund at both "
            "maximum and the original subtotal. "
            "The refund must never be negative."
        ),
        "buggy": (
            "max(0, subtotal * percentage / 100)"
        ),
        "public": [
            (100, 50, 30, 30),
            (100, 20, 50, 20),
            (100, 150, 200, 100)
        ],
        "private": [
            (200, 100, 40, 40),
            (50, 200, 100, 50),
            (100, 0, 50, 0),
            (0, 100, 50, 0)
        ]
    }
}
