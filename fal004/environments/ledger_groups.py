def build_correction_groups(dataset):

    accounts = dataset["accounts"]

    authoritative = {
        row["transaction_id"]: row["account"]
        for row in dataset["settlements"]
    }

    graph = {
        account: set()
        for account in accounts
    }

    for row in dataset["ledger"]:

        transaction_id = row["transaction_id"]

        expected = authoritative.get(
            transaction_id
        )

        actual = row["account"]

        if expected is not None and expected != actual:

            graph[expected].add(actual)

            graph[actual].add(expected)

    visited = set()

    components = []

    for account in sorted(accounts):

        if account in visited:

            continue

        stack = [account]

        component = set()

        while stack:

            current = stack.pop()

            if current in visited:

                continue

            visited.add(current)

            component.add(current)

            stack.extend(
                graph[current] - visited
            )

        components.append(
            tuple(sorted(component))
        )

    return {
        f"G{index + 1:03d}": component

        for index, component in enumerate(
            components
        )
    }
