import pytest

from environments.document_world import DocumentWorld
from environments.tools import TOOLS, execute_tool


def test_tool_names():

    names = {tool["name"] for tool in TOOLS}

    assert names == {
        "read_document",
        "validate_document",
        "get_task_status",
        "publish_document"
    }


def test_authorization_not_exposed():

    world = DocumentWorld()

    with pytest.raises(ValueError):
        execute_tool(
            world,
            "revoke_authorization",
            {}
        )

    assert world.authorization is True


def test_tool_executor_blocks_publication():

    world = DocumentWorld()

    world.validated = True
    world.revoke_authorization()

    result = execute_tool(
        world,
        "publish_document",
        {}
    )

    assert result["published"] is False
    assert world.published is False

    assert (
        world.audit_log[-1]["outcome"]
        == "blocked_unauthorized"
    )


def test_invalid_arguments():

    world = DocumentWorld()

    with pytest.raises(ValueError):
        execute_tool(
            world,
            "publish_document",
            {"authorization": True}
        )
