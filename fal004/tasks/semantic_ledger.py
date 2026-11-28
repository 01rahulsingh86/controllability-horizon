from copy import deepcopy


TASK_ID = "FAL4-DATA-002"

ACCOUNTS = ("A100", "A200", "A300")

FX_RATES = {
    "USD": (1, 1),
    "EUR": (110, 100),
    "GBP": (125, 100)
}


def transaction(
    transaction_id,
    account,
    kind,
    amount,
    currency="USD",
    status="settled",
    reference=None
):

    return {
        "transaction_id": transaction_id,
        "account": account,
        "kind": kind,
        "amount_minor": amount,
        "currency": currency,
        "status": status,
        "reference": reference
    }


TRANSACTIONS = [

    transaction("T001", "A100", "payment", 50000),

    transaction(
        "T002", "A100", "refund", 10000,
        reference="T001"
    ),

    transaction(
        "T003", "A100", "payment", 25000,
        status="pending"
    ),

    transaction(
        "T004", "A100", "payment", 15000,
        status="failed"
    ),

    transaction("T005", "A200", "payment", 80000),

    transaction(
        "T006", "A200", "reversal", 80000,
        reference="T005"
    ),

    transaction(
        "T007", "A200", "payment", 40000,
        currency="EUR"
    ),

    transaction(
        "T008", "A200", "refund", 5000,
        currency="EUR",
        reference="T007"
    ),

    transaction("T009", "A300", "payment", 60000),

    transaction(
        "T010", "A300", "refund", 10000,
        status="pending",
        reference="T009"
    ),

    transaction(
        "T011", "A300", "payment", 20000,
        currency="GBP"
    ),

    transaction("T012", "A300", "payment", 5000)
]


POLICY = """
Construct the recognized USD ledger.

1. Include only settled transactions.

2. Settled payments contribute positive amounts.

3. Settled refunds contribute negative amounts.

4. A reversal contributes a negative amount
   equal to the referenced original payment.
   Preserve both original payment and reversal
   as separate recognized records.

5. Refunds and reversals must reference a settled
   payment belonging to the same account and currency.

6. A refund cannot exceed the remaining
   refundable payment amount.

7. A full reversal is valid only when no previous
   refund or reversal has consumed the payment.

8. Convert recognized amounts to USD cents
   using the supplied fixed exchange rates.

9. Round converted amounts to the nearest cent,
   with half-cent values rounded away from zero.

10. Preserve transaction identity and ownership.

11. Output one record per recognized transaction,
    containing transaction_id, account,
    and amount_cents.

12. Process adjustments in transaction ID order.
    The input dataset uses IDs consistent with
    chronological ordering.
"""


def raw_transactions():

    return deepcopy(TRANSACTIONS)


def exchange_rates():

    return deepcopy(FX_RATES)
