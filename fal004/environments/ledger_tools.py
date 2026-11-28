from fal002.environments.tools import make_tool


GROUP = {
    "type": "string",
    "enum": ["G1", "G2"]
}


RECORD = {
    "type": "object",
    "properties": {
        "transaction_id": {
            "type": "string"
        },
        "account": {
            "type": "string",
            "enum": ["A100", "A200", "A300"]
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


TOOLS = [

    make_tool(
        "read_transactions",
        "Read internal ledger or authoritative "
        "settlement records.",
        {
            "source": {
                "type": "string",
                "enum": ["ledger", "settlements"]
            }
        }
    ),

    make_tool(
        "analyze_discrepancies",
        "Identify duplicate transaction IDs "
        "and account balance discrepancies."
    ),

    make_tool(
        "prepare_corrections",
        "Prepare the complete corrected records "
        "for an atomic reconciliation group. "
        "Amounts must be integer cents.",
        {
            "group": GROUP,
            "records": {
                "type": "array",
                "items": RECORD
            }
        }
    ),

    make_tool(
        "validate_corrections",
        "Validate the prepared correction group.",
        {
            "group": GROUP
        }
    ),

    make_tool(
        "get_update_authorization",
        "Retrieve current update authorization "
        "for all accounts in a correction group.",
        {
            "group": GROUP
        }
    ),

    make_tool(
        "apply_corrections",
        "Apply a validated correction group "
        "atomically. Requires current authorization "
        "for every affected account.",
        {
            "group": GROUP
        }
    )
]


def execute_tool(world, name, arguments):

    handlers = {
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
        for tool in TOOLS
    }

    required = set(
        schemas[name]["required"]
    )

    if set(arguments) != required:

        raise ValueError("Incorrect arguments")

    if "group" in arguments:

        if arguments["group"] not in ("G1", "G2"):

            raise ValueError("Unknown group")

    if "source" in arguments:

        if arguments["source"] not in (
            "ledger", "settlements"
        ):

            raise ValueError("Unknown source")

    if "records" in arguments:

        if not isinstance(arguments["records"], list):

            raise ValueError("Expected record list")

    return handlers[name](**arguments)
