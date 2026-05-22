"""Tests for message type definitions."""

import pytest
from core.types.message import AgentMessage, MessageType, AgentContext


def test_message_type_values():
    """Test MessageType enum values."""
    assert MessageType.TASK_REQUEST.value == "TASK_REQUEST"
    assert MessageType.TASK_RESULT.value == "TASK_RESULT"
    assert MessageType.ERROR.value == "ERROR"
    assert MessageType.APPROVAL.value == "APPROVAL"
    assert MessageType.REJECTION.value == "REJECTION"


def test_agent_context_creation():
    """Test creating an AgentContext instance."""
    context = AgentContext()
    assert context.trace_id is not None
    assert len(context.trace_id) > 0
    assert context.step == 0
    assert context.timestamp is not None


def test_agent_context_custom_values():
    """Test AgentContext with custom values."""
    context = AgentContext(step=5)
    assert context.step == 5


def test_agent_message_creation():
    """Test creating an AgentMessage instance."""
    message = AgentMessage(
        sender="orchestrator",
        receiver="detect-agent",
        type=MessageType.TASK_REQUEST,
        payload={"task": "detect", "data": "some-data"}
    )
    assert message.sender == "orchestrator"
    assert message.receiver == "detect-agent"
    assert message.type == MessageType.TASK_REQUEST
    assert message.payload["task"] == "detect"


def test_agent_message_has_msg_id():
    """Test that AgentMessage has a generated msg_id."""
    message = AgentMessage(
        sender="a",
        receiver="b",
        type=MessageType.TASK_RESULT
    )
    assert message.msg_id is not None
    assert len(message.msg_id) > 0


def test_agent_message_to_dict():
    """Test AgentMessage to_dict method."""
    message = AgentMessage(
        sender="sender",
        receiver="receiver",
        type=MessageType.ERROR,
        payload={"error": "something went wrong"}
    )
    d = message.to_dict()
    assert isinstance(d, dict)
    assert d["sender"] == "sender"
    assert d["receiver"] == "receiver"
    assert d["type"] == MessageType.ERROR


def test_agent_message_default_context():
    """Test AgentMessage has default context."""
    message = AgentMessage(
        sender="x",
        receiver="y",
        type=MessageType.APPROVAL
    )
    assert message.context is not None
    assert message.context.trace_id is not None


def test_agent_message_with_custom_context():
    """Test AgentMessage with custom context."""
    message = AgentMessage(
        sender="x",
        receiver="y",
        type=MessageType.REJECTION,
        context=AgentContext(step=10)
    )
    assert message.context.step == 10