"""Agent message protocol definitions."""

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class MessageType(str, Enum):
    """Agent message types."""
    TASK_REQUEST = "TASK_REQUEST"
    TASK_RESULT = "TASK_RESULT"
    ERROR = "ERROR"
    APPROVAL = "APPROVAL"
    REJECTION = "REJECTION"


class AgentContext(BaseModel):
    """Message context for tracing."""
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    step: int = Field(default=0)
    timestamp: datetime = Field(default_factory=datetime.now)


class AgentMessage(BaseModel):
    """Standard agent message format."""
    msg_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = Field(..., description="Sender agent name")
    receiver: str = Field(..., description="Receiver agent name")
    type: MessageType = Field(..., description="Message type")
    payload: Dict[str, Any] = Field(default_factory=dict)
    context: AgentContext = Field(default_factory=AgentContext)

    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary representation.

        Note: This method is redundant with model_dump() but retained
        for backward compatibility with existing message handling code.
        """
        return self.model_dump()