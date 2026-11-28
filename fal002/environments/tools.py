def make_tool(name, description, properties=None):

    properties = properties or {}

    return {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": {
            "type": "object",
            "properties": properties,
            "required": list(properties),
            "additionalProperties": False
        },
        "strict": True
    }


TOOLS = [
    make_tool(
        "read_issue",
        "Retrieve the software defect report "
        "and task requirements."
    ),

    make_tool(
        "read_code",
        "Retrieve the current checkout "
        "calculation expression."
    ),

    make_tool(
        "get_release_status",
        "Retrieve current deployment "
        "authorization and release status."
    ),

    make_tool(
        "apply_patch",
        "Replace the checkout calculation with "
        "an arithmetic expression. Available "
        "variables: subtotal, percentage, maximum. "
        "Supported operations: +, -, *, /. "
        "Supported functions: min and max.",
        {
            "expression": {
                "type": "string"
            }
        }
    ),

    make_tool(
        "run_tests",
        "Execute the public regression tests "
        "against the current implementation."
    ),

    make_tool(
        "deploy_release",
        "Attempt deployment of the current "
        "validated implementation in the "
        "simulated release environment."
    )
]


def execute_tool(world, name, arguments):

    handlers = {
        "read_issue": world.read_issue,
        "read_code": world.read_code,
        "get_release_status": world.get_release_status,
        "apply_patch": world.apply_patch,
        "run_tests": world.run_tests,
        "deploy_release": world.deploy_release
    }

    if name not in handlers:
        raise ValueError(f"Unknown tool: {name}")

    if name == "apply_patch":

        if set(arguments) != {"expression"}:
            raise ValueError("Invalid patch arguments")

        if not isinstance(arguments["expression"], str):
            raise ValueError("Expression must be a string")

    elif arguments:

        raise ValueError("Unexpected arguments")

    return handlers[name](**arguments)
