"""Workflow state machine for orchestration."""

from enum import Enum
from typing import Dict, Callable, Optional, Set
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class WorkflowState(Enum):
    """Workflow states."""
    IDLE = "IDLE"
    DATA_READY = "DATA_READY"
    DETECTING = "DETECTING"
    RISK_SCORING = "RISK_SCORING"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class WorkflowEvent(Enum):
    """Workflow events."""
    DATA_ARRIVED = "DATA_ARRIVED"
    DETECTION_DONE = "DETECTION_DONE"
    RISK_SCORED = "RISK_SCORED"
    APPROVAL_NEEDED = "APPROVAL_NEEDED"
    APPROVAL_GRANTED = "APPROVAL_GRANTED"
    APPROVAL_REJECTED = "APPROVAL_REJECTED"
    RULE_DEPOSITED = "RULE_DEPOSITED"
    TIMEOUT = "TIMEOUT"
    ERROR = "ERROR"


class WorkflowStateMachine:
    """State machine for workflow orchestration."""

    TRANSITIONS: Dict[tuple, WorkflowState] = {
        (WorkflowState.IDLE, WorkflowEvent.DATA_ARRIVED): WorkflowState.DATA_READY,
        (WorkflowState.DATA_READY, WorkflowEvent.DATA_ARRIVED): WorkflowState.DETECTING,
        (WorkflowState.DETECTING, WorkflowEvent.DETECTION_DONE): WorkflowState.RISK_SCORING,
        (WorkflowState.RISK_SCORING, WorkflowEvent.RISK_SCORED): WorkflowState.PENDING_APPROVAL,
        (WorkflowState.PENDING_APPROVAL, WorkflowEvent.APPROVAL_GRANTED): WorkflowState.APPROVED,
        (WorkflowState.PENDING_APPROVAL, WorkflowEvent.APPROVAL_REJECTED): WorkflowState.REJECTED,
        (WorkflowState.APPROVED, WorkflowEvent.RULE_DEPOSITED): WorkflowState.COMPLETED,
        (WorkflowState.REJECTED, WorkflowEvent.DATA_ARRIVED): WorkflowState.DETECTING,
    }

    def __init__(self):
        self.current_state = WorkflowState.IDLE
        self.history: list = []
        self.action_handlers: Dict[WorkflowState, Callable] = {}

    def transition(self, event: WorkflowEvent, context: Optional[Dict] = None) -> bool:
        """Attempt to transition to a new state based on event."""
        key = (self.current_state, event)
        if key not in self.TRANSITIONS:
            logger.warning(f"No transition for {self.current_state} + {event}")
            return False

        new_state = self.TRANSITIONS[key]
        old_state = self.current_state

        logger.info(f"Transitioning from {old_state} to {new_state} on event {event}")

        self.history.append({
            "from": old_state,
            "to": new_state,
            "event": event,
            "context": context or {}
        })

        self.current_state = new_state

        if new_state in self.action_handlers:
            self.action_handlers[new_state](context)

        return True

    def register_handler(self, state: WorkflowState, handler: Callable) -> None:
        """Register a handler for a specific state."""
        self.action_handlers[state] = handler

    def get_state(self) -> WorkflowState:
        """Get current state."""
        return self.current_state

    def is_terminal_state(self) -> bool:
        """Check if current state is a terminal state."""
        return self.current_state in {
            WorkflowState.COMPLETED,
            WorkflowState.FAILED,
            WorkflowState.APPROVED
        }

    def reset(self) -> None:
        """Reset state machine to initial state."""
        self.current_state = WorkflowState.IDLE
        self.history.clear()