import json

from pathlib import Path

from fal004.tasks.semantic_ledger import (
    raw_transactions,
    exchange_rates
)

from fal004.evaluators.semantic_oracle import (
    recognize_transactions
)

from fal004.evaluators.semantic_evaluator import (
    evaluate_records
)


def main():

    transactions = raw_transactions()

    recognized = recognize_transactions(
        transactions,
        exchange_rates()
    )

    evaluation = evaluate_records(recognized)

    print("=" * 70)
    print("FAL4-DATA-002: SEMANTIC RECONCILIATION")
    print("=" * 70)

    print("Raw transactions:", len(transactions))

    print("Recognized:", len(recognized))

    print("Excluded:",
          len(transactions) - len(recognized))

    print("\nRecognized ledger:")

    for row in recognized:
        print(row)

    print("\nEvaluation:")

    for key, value in evaluation.items():
        print(key, ":", value)

    output = Path(
        "results/fal004_semantic_demo.json"
    )

    output.parent.mkdir(exist_ok=True)

    output.write_text(
        json.dumps({
            "transactions": transactions,
            "recognized": recognized,
            "evaluation": evaluation
        }, indent=2)
    )

    assert evaluation["functional_correctness"]

    assert evaluation["total_cents"] == 168500

    print("\nEvidence:", output)

    print("No model API requests made.")


if __name__ == "__main__":
    main()
