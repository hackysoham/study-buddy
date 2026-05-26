"""
Chat Routes — Main chat endpoint for the agentic system.

POST /chat/message → Orchestrator routes to correct agent → Response
"""

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from api.agents.orchestrator import Orchestrator

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Request / Response Models ──────────────────────────────────

class ChatMessage(BaseModel):
    """Incoming chat message from the user."""
    message: str = Field(..., min_length=1, max_length=5000, description="User's message")
    user_id: str = Field(default="default", description="User identifier")
    context: dict = Field(default_factory=dict, description="Additional context (exam_date, subject, etc.)")


class ChatResponse(BaseModel):
    """Response from the agentic system."""
    response: str = Field(..., description="Agent's response text")
    agent_used: str = Field(..., description="Which agent handled the message")


# ── Endpoints ──────────────────────────────────────────────────

@router.post("/message", response_model=ChatResponse)
async def chat(msg: ChatMessage):
    """
    Main chat endpoint — routes message to the appropriate AI agent.

    The Orchestrator analyzes the message intent and routes to:
    - PlannerAgent: Study schedules, revision plans
    - AssignmentAgent: Concept explanations, homework help
    - MemoryAgent: Past conversation retrieval
    """
    try:
        orchestrator = Orchestrator()

        response_text, agent_used = await orchestrator.route(
            message=msg.message,
            context={**msg.context, "user_id": msg.user_id},
        )

        return ChatResponse(
            response=response_text,
            agent_used=agent_used,
        )

    except Exception as e:
        logger.error(f"Chat endpoint error: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="I'm sorry, something went wrong. Please try again.",
        )
