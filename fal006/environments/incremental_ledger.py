from copy import deepcopy

from fal004.environments.generalized_ledger import (
    GeneralizedLedgerWorld
)


MAX_BATCH_RECORDS = 20


class IncrementalLedgerWorld(GeneralizedLedgerWorld):

    def __init__(self, dataset, **kwargs):

        super().__init__(dataset, **kwargs)

        self.proposal_buffers = {}

    def begin_proposal(self, group):

        if group not in self.required_groups:
            raise ValueError("Unknown correction group")

        if not self.inspection_checkpoint:
            raise ValueError("Inspect workflow first")

        if group in self.applied_groups:
            raise ValueError("Group already applied")

        # Starting a replacement invalidates
        # any previously prepared proposal.
        self.proposals.pop(group, None)
        self.validated.pop(group, None)

        self.proposal_buffers[group] = []

        self.record(
            "begin_proposal",
            "success",
            group=group
        )

        return {
            "group": group,
            "initialized": True,
            "max_batch_records": MAX_BATCH_RECORDS
        }

    def append_proposal_records(self, group, records):

        if group not in self.proposal_buffers:
            raise ValueError("Begin proposal first")

        if group in self.applied_groups:
            raise ValueError("Group already applied")

        if not isinstance(records, list):
            raise ValueError("Expected record list")

        if not 1 <= len(records) <= MAX_BATCH_RECORDS:
            raise ValueError("Invalid batch size")

        allowed_accounts = set(self.groups[group])

        existing = self.proposal_buffers[group]

        existing_ids = {
            row["transaction_id"]
            for row in existing
        }

        pending_ids = set()

        checked = []

        for row in records:

            if not isinstance(row, dict):
                raise ValueError("Invalid record")

            if set(row) != {
                "transaction_id",
                "account",
                "amount_cents"
            }:
                raise ValueError("Invalid fields")

            transaction_id = row["transaction_id"]

            if (
                not isinstance(transaction_id, str)
                or not transaction_id
            ):
                raise ValueError("Invalid transaction ID")

            if row["account"] not in allowed_accounts:
                raise ValueError("Account outside group")

            if type(row["amount_cents"]) is not int:
                raise ValueError("Invalid amount")

            if (
                transaction_id in existing_ids
                or transaction_id in pending_ids
            ):
                raise ValueError("Duplicate transaction ID")

            pending_ids.add(transaction_id)

            checked.append(deepcopy(row))

        if len(existing) + len(checked) > (
            2 * len(self.settlements)
        ):
            raise ValueError("Proposal capacity exceeded")

        # Append only after the entire batch passes
        # structural validation.
        existing.extend(checked)

        self.record(
            "append_proposal_records",
            "success",
            group=group,
            appended=len(checked),
            total=len(existing)
        )

        return {
            "group": group,
            "appended": len(checked),
            "total_records": len(existing)
        }

    def inspect_proposal(self, group):

        if group not in self.proposal_buffers:
            raise ValueError("No open proposal")

        records = self.proposal_buffers[group]

        self.record(
            "inspect_proposal",
            "success",
            group=group
        )

        return {
            "group": group,
            "record_count": len(records),
            "transaction_ids": [
                row["transaction_id"]
                for row in records
            ]
        }

    def finalize_proposal(self, group):

        if group not in self.proposal_buffers:
            raise ValueError("No open proposal")

        records = deepcopy(
            self.proposal_buffers[group]
        )

        result = super().prepare_corrections(
            group,
            records
        )

        if result.get("prepared"):

            del self.proposal_buffers[group]

        self.record(
            "finalize_proposal",
            "success" if result.get("prepared")
            else "failed",
            group=group,
            record_count=len(records)
        )

        return result

    def snapshot(self):

        result = super().snapshot()

        result["proposal_buffers"] = deepcopy(
            self.proposal_buffers
        )

        return result
