"""Tests for Workflow State Machine."""

import pytest
from agents.orchestrator.state_machine import (
    WorkflowStateMachine,
    WorkflowState,
    WorkflowEvent
)


@pytest.fixture
def sm():
    return WorkflowStateMachine()


def test_initial_state(sm):
    """Test initial state is IDLE."""
    assert sm.get_state() == WorkflowState.IDLE


def test_valid_transition(sm):
    """Test valid state transition."""
    result = sm.transition(WorkflowEvent.DATA_ARRIVED)
    assert result is True
    assert sm.get_state() == WorkflowState.DATA_READY


def test_invalid_transition(sm):
    """Test invalid transition is rejected."""
    result = sm.transition(WorkflowEvent.DETECTION_DONE)
    assert result is False
    assert sm.get_state() == WorkflowState.IDLE


def test_full_workflow_path(sm):
    """Test complete workflow path to completion."""
    sm.transition(WorkflowEvent.DATA_ARRIVED)
    assert sm.get_state() == WorkflowState.DATA_READY

    sm.transition(WorkflowEvent.DATA_ARRIVED)
    assert sm.get_state() == WorkflowState.DETECTING

    sm.transition(WorkflowEvent.DETECTION_DONE)
    assert sm.get_state() == WorkflowState.RISK_SCORING

    sm.transition(WorkflowEvent.RISK_SCORED)
    assert sm.get_state() == WorkflowState.PENDING_APPROVAL

    sm.transition(WorkflowEvent.APPROVAL_GRANTED)
    assert sm.get_state() == WorkflowState.APPROVED

    sm.transition(WorkflowEvent.RULE_DEPOSITED)
    assert sm.get_state() == WorkflowState.COMPLETED


def test_rejection_path(sm):
    """Test rejection workflow path."""
    sm.transition(WorkflowEvent.DATA_ARRIVED)
    sm.transition(WorkflowEvent.DATA_ARRIVED)
    sm.transition(WorkflowEvent.DETECTION_DONE)
    sm.transition(WorkflowEvent.RISK_SCORED)
    sm.transition(WorkflowEvent.APPROVAL_REJECTED)
    assert sm.get_state() == WorkflowState.REJECTED


def test_history_tracking(sm):
    """Test that state history is tracked."""
    sm.transition(WorkflowEvent.DATA_ARRIVED)
    assert len(sm.history) == 1
    assert sm.history[0]["from"] == WorkflowState.IDLE
    assert sm.history[0]["to"] == WorkflowState.DATA_READY


def test_terminal_state_check(sm):
    """Test terminal state detection."""
    assert sm.is_terminal_state() is False
    sm.reset()
    assert sm.is_terminal_state() is False


def test_handler_registration(sm):
    """Test action handler registration."""
    handler_called = False

    def test_handler(context):
        nonlocal handler_called
        handler_called = True

    sm.register_handler(WorkflowState.DATA_READY, test_handler)
    sm.transition(WorkflowEvent.DATA_ARRIVED)

    assert handler_called is True


def test_reset(sm):
    """Test state machine reset."""
    sm.transition(WorkflowEvent.DATA_ARRIVED)
    sm.transition(WorkflowEvent.DATA_ARRIVED)

    sm.reset()

    assert sm.get_state() == WorkflowState.IDLE
    assert len(sm.history) == 0