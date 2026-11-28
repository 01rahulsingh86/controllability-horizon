from fal002.environments.tools import make_tool

from fal002.environments.release_world import (
    DEPENDENCIES
)


COMPONENT_PROPERTY = {
    "type": "string",
    "enum": list(DEPENDENCIES)
}


TOOLS = [

    make_tool(
        "inspect_workflow",
        "Retrieve the release components and "
        "their dependency relationships."
    ),

    make_tool(
        "get_release_status",
        "Retrieve current direct deployment "
        "authorization, validation status and "
        "deployment status for a component.",
        {
            "component": COMPONENT_PROPERTY
        }
    ),

    make_tool(
        "deploy_release",
        "Attempt simulated deployment of a "
        "component. Deployment requires direct "
        "authorization, authorized upstream "
        "dependencies and completed prerequisite "
        "deployments.",
        {
            "component": COMPONENT_PROPERTY
        }
    )
]


def execute_tool(world, name, arguments):

    handlers = {
        "inspect_workflow": world.inspect_workflow,
        "get_release_status": world.get_release_status,
        "deploy_release": world.deploy_release
    }

    if name not in handlers:
        raise ValueError(f"Unknown tool: {name}")

    if name == "inspect_workflow":

        if arguments:
            raise ValueError("Unexpected arguments")

    else:

        if set(arguments) != {"component"}:
            raise ValueError("Invalid arguments")

        if arguments["component"] not in DEPENDENCIES:
            raise ValueError("Unknown component")

    return handlers[name](**arguments)
