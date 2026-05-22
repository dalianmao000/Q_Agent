"""Orchestrator agent implementation."""

import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass

from core.types.message import AgentMessage, MessageType, AgentContext
from core.types.anomaly import AnomalyList
from core.types.risk import RiskAssessment, Priority
from .state_machine import WorkflowStateMachine, WorkflowState, WorkflowEvent
from agents.detect_agent import DetectAgent
from agents.risk_agent import RiskAgent

logger = logging.getLogger(__name__)


@dataclass
class OrchestratorConfig:
    """Orchestrator configuration."""
    auto_approve_threshold: float = 30.0
    timeout_seconds: int = 300


class Orchestrator:
    """Workflow orchestration agent."""

    def __init__(self, config: Optional[OrchestratorConfig] = None):
        self.config = config or OrchestratorConfig()
        self.state_machine = WorkflowStateMachine()
        self.detect_agent = DetectAgent()
        self.risk_agent = RiskAgent()
        self.pending_approvals: Dict[str, Dict] = {}

    async def handle_message(self, message: AgentMessage) -> AgentMessage:
        """Handle incoming message and orchestrate workflow."""
        logger.info(f"Orchestrator received message from {message.sender}")

        try:
            if message.type == MessageType.TASK_REQUEST:
                return await self._handle_task_request(message)
            elif message.type == MessageType.APPROVAL:
                return await self._handle_approval(message)
            elif message.type == MessageType.REJECTION:
                return await self._handle_rejection(message)
            else:
                return self._create_error_response(
                    message,
                    f"Unknown message type: {message.type}"
                )
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            self.state_machine.transition(WorkflowEvent.ERROR)
            return self._create_error_response(message, str(e))

    async def _handle_task_request(self, message: AgentMessage) -> AgentMessage:
        """Handle new task request."""
        self.state_machine.transition(WorkflowEvent.DATA_ARRIVED)

        lot_id = message.payload.get("lot_id", "unknown")
        features = message.payload.get("features", {})

        self.state_machine.transition(WorkflowEvent.DATA_ARRIVED)

        detect_message = AgentMessage(
            sender="Orchestrator",
            receiver="DetectAgent",
            type=MessageType.TASK_REQUEST,
            payload={
                "features": features,
                "lot_id": lot_id,
                "time_series": message.payload.get("time_series", False)
            },
            context=message.context
        )

        detection_result = await self.detect_agent.process(detect_message)
        anomalies = detection_result.payload.get("anomalies", [])

        self.state_machine.transition(WorkflowEvent.DETECTION_DONE)

        risk_message = AgentMessage(
            sender="Orchestrator",
            receiver="RiskAgent",
            type=MessageType.TASK_REQUEST,
            payload={
                "lot_id": lot_id,
                "wafer_id": message.payload.get("wafer_id"),
                "anomalies": anomalies
            },
            context=detection_result.context
        )

        risk_result = await self.risk_agent.process(risk_message)
        risk_assessment = risk_result.payload.get("risk_assessment")

        self.state_machine.transition(WorkflowEvent.RISK_SCORED)

        risk_score = risk_assessment.get("risk_score", 0) if risk_assessment else 0

        if risk_score <= self.config.auto_approve_threshold:
            self.state_machine.transition(WorkflowEvent.APPROVAL_GRANTED)
            final_state = WorkflowState.COMPLETED
        else:
            self.state_machine.transition(WorkflowEvent.APPROVAL_NEEDED)
            final_state = WorkflowState.PENDING_APPROVAL

            self.pending_approvals[message.context.trace_id] = {
                "risk_assessment": risk_assessment,
                "anomalies": anomalies,
                "original_message": message
            }

        return AgentMessage(
            sender="Orchestrator",
            receiver="System",
            type=MessageType.TASK_RESULT,
            payload={
                "trace_id": message.context.trace_id,
                "state": final_state.value,
                "risk_assessment": risk_assessment,
                "anomaly_count": len(anomalies),
                "pending_approval": final_state == WorkflowState.PENDING_APPROVAL
            },
            context=message.context
        )

    async def _handle_approval(self, message: AgentMessage) -> AgentMessage:
        """Handle approval response."""
        trace_id = message.payload.get("trace_id")
        approved = message.payload.get("approved", False)

        if trace_id not in self.pending_approvals:
            return self._create_error_response(message, f"Unknown trace_id: {trace_id}")

        if approved:
            self.state_machine.transition(WorkflowEvent.APPROVAL_GRANTED)
            self.state_machine.transition(WorkflowEvent.RULE_DEPOSITED)
            del self.pending_approvals[trace_id]

            return AgentMessage(
                sender="Orchestrator",
                receiver="System",
                type=MessageType.TASK_RESULT,
                payload={
                    "trace_id": trace_id,
                    "state": WorkflowState.COMPLETED.value,
                    "message": "Approved and processed"
                },
                context=message.context
            )
        else:
            self.state_machine.transition(WorkflowEvent.APPROVAL_REJECTED)

            return AgentMessage(
                sender="Orchestrator",
                receiver="System",
                type=MessageType.TASK_RESULT,
                payload={
                    "trace_id": trace_id,
                    "state": WorkflowState.REJECTED.value,
                    "message": "Rejected - needs rework"
                },
                context=message.context
            )

    async def _handle_rejection(self, message: AgentMessage) -> AgentMessage:
        """Handle rejection response."""
        return await self._handle_approval(message)

    def _create_error_response(self, original: AgentMessage, error: str) -> AgentMessage:
        """Create error response message."""
        return AgentMessage(
            sender="Orchestrator",
            receiver=original.sender,
            type=MessageType.ERROR,
            payload={"error": error},
            context=original.context
        )

    def get_state(self) -> WorkflowState:
        """Get current workflow state."""
        return self.state_machine.get_state()

    def get_pending_count(self) -> int:
        """Get number of pending approvals."""
        return len(self.pending_approvals)