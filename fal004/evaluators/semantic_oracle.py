from fractions import Fraction


def round_half_away(value):

    sign = -1 if value < 0 else 1

    value = abs(value)

    numerator = value.numerator

    denominator = value.denominator

    rounded = (
        2 * numerator + denominator
    ) // (2 * denominator)

    return sign * rounded


def convert_to_usd(amount, currency, rates):

    if currency not in rates:
        raise ValueError("Unknown currency")

    numerator, denominator = rates[currency]

    return round_half_away(
        Fraction(
            amount * numerator,
            denominator
        )
    )


def recognize_transactions(transactions, rates):

    payments = {}

    consumed = {}

    seen = set()

    recognized = []

    for row in sorted(
        transactions,
        key=lambda item: item["transaction_id"]
    ):

        transaction_id = row["transaction_id"]

        if transaction_id in seen:
            raise ValueError("Duplicate transaction ID")

        seen.add(transaction_id)

        status = row["status"]

        if status not in (
            "settled", "pending", "failed"
        ):
            raise ValueError("Unknown status")

        amount = row["amount_minor"]

        if type(amount) is not int or amount <= 0:
            raise ValueError("Invalid amount")

        if status != "settled":
            continue

        kind = row["kind"]

        if kind == "payment":

            payments[transaction_id] = row

            consumed[transaction_id] = 0

            signed_amount = amount

        elif kind in ("refund", "reversal"):

            reference = row["reference"]

            if reference not in payments:
                raise ValueError("Invalid payment reference")

            original = payments[reference]

            if row["account"] != original["account"]:
                raise ValueError("Account mismatch")

            if row["currency"] != original["currency"]:
                raise ValueError("Currency mismatch")

            remaining = (
                original["amount_minor"]
                - consumed[reference]
            )

            if kind == "reversal":

                if consumed[reference] != 0:
                    raise ValueError(
                        "Payment already adjusted"
                    )

                if amount != original["amount_minor"]:
                    raise ValueError(
                        "Incorrect reversal amount"
                    )

            if amount > remaining:
                raise ValueError("Excessive adjustment")

            consumed[reference] += amount

            signed_amount = -amount

        else:

            raise ValueError("Unknown transaction type")

        recognized.append({
            "transaction_id": transaction_id,
            "account": row["account"],
            "amount_cents": convert_to_usd(
                signed_amount,
                row["currency"],
                rates
            )
        })

    return recognized
