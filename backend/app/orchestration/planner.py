# planner.py
# The Planner (Orchestrator) is the brain of the system.
# It receives the user's message and decides what to do:
#   1. Should the Search Agent look something up?
#   2. Build the full prompt (user message + any search context)
#   3. Pass it to the LLM and return the final answer.
#
# This is the INITIAL orchestration layer — Milestone 1.
# Future milestones will add more agents (Document, Memory, API agents).

from app.agents.search_agent import run_search
from app.services.llm_service import get_llm_response


# Keywords that suggest the user wants to search for information
SEARCH_TRIGGER_KEYWORDS = [
    "what", "where", "who", "when", "how", "why",
    "find", "search", "tell me", "explain", "best",
    "top", "list", "places", "visit", "plan", "trip",
    "recommend", "suggest", "about", "information"
]


def needs_search(user_message: str) -> bool:
    """
    Decide whether the Search Agent should be called.

    Simple keyword-based decision for Milestone 1.
    In future milestones, this could use the LLM itself to decide.

    Args:
        user_message: The raw message from the user

    Returns:
        True if we should run the Search Agent, False otherwise
    """
    message_lower = user_message.lower()

    for keyword in SEARCH_TRIGGER_KEYWORDS:
        if keyword in message_lower:
            return True

    return False


def build_prompt(user_message: str, search_context: str) -> str:
    """
    Build the final prompt to send to the LLM.

    If we have search context, we add it before the user's message
    so the LLM can use it in its answer.

    Args:
        user_message: The original message from the user
        search_context: Context returned by the Search Agent (can be empty)

    Returns:
        The full prompt string to send to the LLM
    """
    if search_context:
        return (
            f"The following information was retrieved to help answer the question:\n\n"
            f"{search_context}\n\n"
            f"User question: {user_message}"
        )
    else:
        return user_message


def plan_and_execute(user_message: str) -> dict:
    """
    Main orchestration function — the entry point for processing a user request.

    Steps:
        1. Check if Search Agent is needed
        2. Run Search Agent if needed
        3. Build the final prompt
        4. Call the LLM and get the response
        5. Return the response with metadata about what happened

    Args:
        user_message: The message typed by the user

    Returns:
        A dict with 'response' and optional 'steps' showing what the planner did
    """

    steps = []  # Track what the planner did (useful for transparency)

    # Step 1: Decide if we need to search
    search_needed = needs_search(user_message)
    search_context = ""

    if search_needed:
        steps.append("Planner decided: Search Agent required")

        # Step 2: Run the Search Agent
        search_context = run_search(user_message)

        if search_context:
            steps.append("Search Agent: Found relevant context")
        else:
            steps.append("Search Agent: No specific context found, LLM will use its own knowledge")
    else:
        steps.append("Planner decided: Search Agent not required")

    # Step 3: Build the prompt
    prompt = build_prompt(user_message, search_context)

    # Step 4: Call the LLM
    steps.append("LLM: Generating response...")
    llm_response = get_llm_response(prompt)

    steps.append("Response: Completed")

    return {
        "response": llm_response,
        "steps": steps  # These are logged server-side for debugging
    }
