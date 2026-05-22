"""Tests for workflow type definitions."""

import pytest
from core.types.workflow import WorkflowState, WorkflowEvent


def test_workflow_state_values():
    """Test WorkflowState enum values."""
    assert WorkflowState.IDLE.value == "IDLE"
    assert WorkflowState.DATA_READY.value == "DATA_READY"
    assert WorkflowState.DETECTING.value == "DETECTING"
    assert WorkflowState.RISK_SCORING.value == "RISK_SCORING"
    assert WorkflowState.PENDING_APPROVAL.value == "PENDING_APPROVAL"
    assert WorkflowState.APPROVED.value == "APPROVED"
    assert WorkflowState.REJECTED.value == "REJECTED"
    assert WorkflowState.COMPLETED.value == "COMPLETED"
    assert WorkflowState.FAILED.value == "FAILED"


def test_workflow_event_values():
    """Test WorkflowEvent enum values."""
    assert WorkflowEvent.DATA_ARRIVED.value == "DATA_ARRIVED"
    assert WorkflowEvent.DETECTION_DONE.value == "DETECTION_DONE"
    assert WorkflowEvent.RISK_SCORED.value == "RISK_SCORED"
    assert WorkflowEvent.APPROVAL_NEEDED.value == "APPROVAL_NEEDED"
    assert WorkflowEvent.APPROVAL_GRANTED.value == "APPROVAL_GRANTED"
    assert WorkflowEvent.APPROVAL_REJECTED.value == "APPROVAL_REJECTED"
    assert WorkflowEvent.RULE_DEPOSITED.value == "RULE_DEPOSITED"
    assert WorkflowEvent.TIMEOUT.value == "TIMEOUT"
    assert WorkflowEvent.ERROR.value == "ERROR"


def test_workflow_state_string_enum():
    """Test WorkflowState is a string enum."""
    state = WorkflowState.DATA_READY
    assert isinstance(state, str)
    assert state.value == "DATA_READY"


def test_workflow_event_string_enum():
    """Test WorkflowEvent is a string enum."""
    event = WorkflowEvent.APPROVAL_GRANTED
    assert isinstance(event, str)
    assert event.value == "APPROVAL_GRANTED"


def test_workflow_states_count():
    """Test we have expected number of workflow states."""
    states = list(WorkflowState)
    assert len(states) == 9


def test_workflow_events_count():
    """Test we have expected number of workflow events."""
    events = list(WorkflowEvent)
    assert len(events) == 9