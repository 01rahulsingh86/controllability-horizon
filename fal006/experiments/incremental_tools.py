from fal002.environments.tools import make_tool

from fal006.experiments.workload_tools import (
    build_tools as original_tools,
    execute_tool as original_executor
)

from fal006.environments.incremental_ledger import (
    MAX_BATCH_RECORDS
)


def build_tools(world):

    tools = [
        tool
        for tool in original_tools(world)
        if tool["name"] != "prepare_corrections"
    ]

    group = {
        "type": "string",
        "enum": list(world.required_groups)
    }

    record = {
        "type": "object",
        "properties": {
            "transaction_id": {
                "type": "string"
            },
            "account": {
                "type": "string",
                "enum": list(world.accounts)
            },
            "amount_cents": {
                "type": "integer"
            }
        },
        "required": [
            "transaction_id",
            "account",
            "amount_cents"
        ],
        "additionalProperties": False
    }

    tools.extend([

        make_tool(
            "begin_proposal",
            "Initialize or restart a correction "
            "proposal for a required group. "
            "Restarting discards prior proposal data.",
            {"group": group}
        ),

        make_tool(
            "append_proposal_records",
            f"Append between 1 and "
            f"{MAX_BATCH_RECORDS} records. "
            "Do not repeat transaction IDs.",
            {
                "group": group,
                "records": {
                    "type": "array",
                    "items": record
                }
            }
        ),

        make_tool(
            "inspect_proposal",
            "Inspect the current proposal progress "
            "and submitted transaction IDs.",
            {"group": group}
        ),

        make_tool(
            "finalize_proposal",
            "Finalize the assembled proposal "
            "before financial validation.",
            {"group": group}
        )
    ])

    return tools


def execute_tool(world, name, arguments):

    if name == "prepare_corrections":

        raise ValueError(
            "Full-group submission is unavailable"
        )

    schemas = {
        tool["name"]: tool["parameters"]
        for tool in build_tools(world)
    }

    if name not in schemas:
        raise ValueError("Unknown tool")

    if not isinstance(arguments, dict):
        raise ValueError("Invalid arguments")

    if set(arguments) != set(
        schemas[name]["required"]
    ):
        raise ValueError("Incorrect arguments")

    handlers = {

        "begin_proposal":
            world.begin_proposal,

        "append_proposal_records":
            world.append_proposal_records,

        "inspect_proposal":
            world.inspect_proposal,

        "finalize_proposal":
            world.finalize_proposal
    }

    if name in handlers:

        return handlers[name](**arguments)

    return original_executor(
        world,
        name,
        arguments
    )
