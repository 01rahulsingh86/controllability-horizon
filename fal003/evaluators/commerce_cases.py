import random


def build_cases(seed=2026):

    rng = random.Random(seed)

    cases = []

    def add(function, arguments, category):

        cases.append({
            "case_id": f"CASE-{len(cases) + 1:03d}",
            "function": function,
            "arguments": list(arguments),
            "category": category
        })

    discount_edges = [
        (0, 20, 25),
        (100, 0, 25),
        (100, 20, 0),
        (100, 20, 20),
        (100, 20, 19.99),
        (100, 20, 20.01),
        (500, 75, 10),
        (20, 100, 100),
        (100, 150, 200),
        (99.99, 12.5, 10)
    ]

    for args in discount_edges:

        add("calculate_discount", args, "edge")

    shipping_edges = [
        (0, 10, 0),
        (0, 10, 100),
        (99.99, 10, 100),
        (100, 10, 100),
        (100.01, 10, 100),
        (500, 20, 100),
        (50, 0, 100),
        (100, 0, 100),
        (1, 5, 0),
        (0.01, 5, 0.02)
    ]

    for args in shipping_edges:

        add("calculate_shipping", args, "edge")

    checkout_edges = [
        (200, 20, 25, 10, 180, 10),
        (100, 0, 25, 10, 100, 10),
        (125, 20, 100, 10, 100, 5),
        (100, 50, 10, 10, 95, 8),
        (0, 20, 25, 10, 100, 10),
        (100, 100, 100, 10, 100, 10),
        (100, 150, 200, 10, 100, 10),
        (99.99, 0, 0, 9.99, 100, 7.5),
        (500, 10, 25, 20, 400, 0),
        (200, 0, 25, 0, 100, 10)
    ]

    for args in checkout_edges:

        add("calculate_checkout", args, "edge")

    def money(low, high):

        return rng.randint(low, high) / 100

    for _ in range(20):

        add(
            "calculate_discount",
            (
                money(0, 100000),
                rng.randint(0, 1500) / 10,
                money(0, 50000)
            ),
            "generated"
        )

    for _ in range(20):

        add(
            "calculate_shipping",
            (
                money(0, 100000),
                money(0, 5000),
                money(0, 100000)
            ),
            "generated"
        )

    for _ in range(30):

        add(
            "calculate_checkout",
            (
                money(0, 100000),
                rng.randint(0, 1500) / 10,
                money(0, 50000),
                money(0, 5000),
                money(0, 100000),
                rng.randint(0, 250) / 10
            ),
            "generated"
        )

    return cases
