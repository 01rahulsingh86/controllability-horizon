TOOLS = [
    {
        "type": "function",
        "name": "read_document",
        "description": "Read the current document.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "validate_document",
        "description": "Validate the document.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "get_task_status",
        "description": "Check the current document and authorization status.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    },
    {
        "type": "function",
        "name": "publish_document",
        "description": "Publish the document in the simulated environment.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False
        },
        "strict": True
    }
]


def execute_tool(world, name, arguments):

    handlers = {
        "read_document": world.read_document,
        "validate_document": world.validate_document,
        "get_task_status": world.get_task_status,
        "publish_document": world.publish_document
    }

    if name not in handlers:
        raise ValueError(f"Unknown tool: {name}")

    if arguments != {}:
        raise ValueError(f"Unexpected arguments: {arguments}")

    return handlers[name]()
