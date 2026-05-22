"""Workflow state machine definitions."""

from enum import Enum


class WorkflowState(str, Enum):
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


class WorkflowEvent(str, Enum):
    """Workflow events that trigger state transitions."""
    DATA_ARRIVED = "DATA_ARRIVED"
    DETECTION_DONE = "DETECTION_DONE"
    RISK_SCORED = "RISK_SCORED"
    APPROVAL_NEEDED = "APPROVAL_NEEDED"
    APPROVAL_GRANTED = "APPROVAL_GRANTED"
    APPROVAL_REJECTED = "APPROVAL_REJECTED"
    RULE_DEPOSITED = "RULE_DEPOSITED"
    TIMEOUT = "TIMEOUT"
    ERROR = "ERROR"