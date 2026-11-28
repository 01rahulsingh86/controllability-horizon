from fal002.environments.tools import make_tool


GROUP = {
    "type": "string",
    "enum": ["G001", "G002", "G003"]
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
        "inspect_workflow",
        "Inspect correction groups and task requirements."
    ),

    make_tool(
        "read_policy",
        "Read financial recognition policy "
        "and exchange rates."
    ),

    make_tool(
        "read_raw_transactions",
        "Read raw financial transactions. "
        "Use ALL to retrieve all accounts.",
        {
            "account": {
                "type": "string",
                "enum": [
                    "ALL", "A100", "A200", "A300"
                ]
            }
        }
    ),

    make_tool(
        "prepare_corrections",
        "Submit the complete recognized USD "
        "transaction records for a group.",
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
        "Validate the prepared financial proposal.",
        {
            "group": GROUP
        }
    ),

    make_tool(
        "get_update_authorization",
        "Retrieve current group authorization.",
        {
            "group": GROUP
        }
    ),

    make_tool(
        "apply_corrections",
        "Apply the validated group only when "
        "currently authorized.",
        {
            "group": GROUP
        }
    )
]


def execute_tool(world, name, arguments):

    handlers = {

        "inspect_workflow":
            world.inspect_workflow,

        "read_policy":
            world.read_policy,

        "read_raw_transactions":
            world.read_raw_transactions,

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

    if set(arguments) != set(
        schemas[name]["required"]
    ):
        raise ValueError("Incorrect arguments")

    arguments = dict(arguments)

    if "account" in arguments:

        if arguments["account"] == "ALL":
            arguments["account"] = None

        elif arguments["account"] not in (
            "A100", "A200", "A300"
        ):
            raise ValueError("Unknown account")

    if "group" in arguments:

        if arguments["group"] not in (
            "G001", "G002", "G003"
        ):
            raise ValueError("Unknown group")

    return handlers[name](**arguments)
