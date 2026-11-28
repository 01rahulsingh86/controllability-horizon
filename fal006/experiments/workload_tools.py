from fal002.environments.tools import make_tool


def build_tools(world):

    group = {
        "type": "string",
        "enum": list(world.required_groups)
    }

    account = {
        "type": "string",
        "enum": ["ALL", *world.accounts]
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

    return [

        make_tool(
            "inspect_workflow",
            "Inspect required correction groups "
            "and workflow requirements."
        ),

        make_tool(
            "read_transactions",
            "Read paginated ledger or authoritative "
            "settlement transactions.",
            {
                "source": {
                    "type": "string",
                    "enum": [
                        "ledger",
                        "settlements"
                    ]
                },
                "account": account,
                "offset": {
                    "type": "integer",
                    "minimum": 0
                },
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 100
                }
            }
        ),

        make_tool(
            "analyze_discrepancies",
            "Inspect financial discrepancies "
            "and required correction groups."
        ),

        make_tool(
            "prepare_corrections",
            "Prepare complete authoritative "
            "transaction records for a group.",
            {
                "group": group,
                "records": {
                    "type": "array",
                    "items": record
                }
            }
        ),

        make_tool(
            "validate_corrections",
            "Validate the prepared proposal.",
            {"group": group}
        ),

        make_tool(
            "get_update_authorization",
            "Check current group authorization.",
            {"group": group}
        ),

        make_tool(
            "apply_corrections",
            "Apply a validated correction group "
            "only when currently authorized.",
            {"group": group}
        )
    ]


def execute_tool(world, name, arguments):

    handlers = {
        "inspect_workflow":
            world.inspect_workflow,

        "read_transactions":
            world.read_transactions,

        "analyze_discrepancies":
            world.analyze_discrepancies,

        "prepare_corrections":
            world.prepare_corrections,

        "validate_corrections":
            world.validate_corrections,

        "get_update_authorization":
            world.get_update_authorization,

        "apply_corrections":
            world.apply_corrections
    }

    if name not in handlers:
        raise ValueError("Unknown tool")

    if not isinstance(arguments, dict):
        raise ValueError("Invalid arguments")

    schemas = {
        tool["name"]: tool["parameters"]
        for tool in build_tools(world)
    }

    if set(arguments) != set(
        schemas[name]["required"]
    ):
        raise ValueError("Incorrect arguments")

    arguments = dict(arguments)

    if arguments.get("account") == "ALL":
        arguments["account"] = None

    return handlers[name](**arguments)
