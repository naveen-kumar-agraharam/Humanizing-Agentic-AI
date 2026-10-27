# chat.py
# This file defines the API route handlers for the chat feature.
# Routes defined here:
#   GET  /health       → Simple health check
#   POST /api/chat     → Main chat endpoint (processes user messages)

from fastapi import APIRouter, HTTPException
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.orchestration.planner import plan_and_execute
from app.services.llm_service import get_gemini_call_count

# Create a router — this gets registered in main.py
router = APIRouter()

# Global counter for incoming chat requests
_chat_request_counter = 0


@router.get("/health")
def health_check():
    """
    Simple endpoint to verify the backend is running.
    Used to test if the server is up before sending chat messages.
    """
    return {"status": "ok"}


@router.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Main chat endpoint.

    Receives a user message, runs it through the Planner/Orchestrator,
    and returns the AI's response.

    Request body:  { "message": "What is Agentic AI?" }
    Response body: { "response": "Agentic AI is..." }
    """
    global _chat_request_counter
    _chat_request_counter += 1
    req_id = _chat_request_counter

    # Validate that the message is not empty
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    user_msg = request.message.strip()
    calls_before = get_gemini_call_count()

    print(f"\n{'=' * 65}")
    print(f"[CHAT REQUEST #{req_id}] INCOMING: '{user_msg[:60]}{'...' if len(user_msg) > 60 else ''}'")
    print(f"[CHAT REQUEST #{req_id}] Handing off to planner...")

    # Hand off to the Planner — this is where all the magic happens
    result = plan_and_execute(user_msg)

    calls_after = get_gemini_call_count()
    gemini_calls_for_this_msg = calls_after - calls_before

    # Log the steps to the server console (useful for debugging)
    print("=== Planner Steps ===")
    for step in result.get("steps", []):
        print(f"  >> {step}")
    print("=====================")
    print(f"[CHAT REQUEST #{req_id}] COMPLETED.")
    print(f"[CHAT REQUEST #{req_id}] EXACT GEMINI API CALLS TRIGGERED FOR THIS USER MESSAGE: {gemini_calls_for_this_msg}")
    print(f"{'=' * 65}\n")

    return ChatResponse(response=result["response"])
