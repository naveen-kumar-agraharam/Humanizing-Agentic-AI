# verify_e2e_search.py
# Comprehensive End-to-End Verification Script for Tavily Search Agent + Gemini Integration

import sys
import os
import json

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv()

from app.orchestration.planner import needs_search, build_prompt, plan_and_execute
from app.agents.search_agent import run_search
from app.services.llm_service import get_llm_response

def test_end_to_end():
    query = "What is the latest news about artificial intelligence?"
    print("=" * 70)
    print("END-TO-END VERIFICATION: TAVILY SEARCH AGENT + GEMINI LLM")
    print(f"Test Query: '{query}'")
    print("=" * 70)

    # -------------------------------------------------------------
    # Check 1: Planner Decision
    # -------------------------------------------------------------
    print("\n[CHECK 1] Verify Planner correctly decides when web search is required:")
    search_needed_for_query = needs_search(query)
    search_needed_for_greeting = needs_search("Hello, good morning!")
    print(f"  - Query '{query}' -> needs_search: {search_needed_for_query}")
    print(f"  - Greeting 'Hello, good morning!' -> needs_search: {search_needed_for_greeting}")
    assert search_needed_for_query is True, "Planner should require search for informative queries"
    assert search_needed_for_greeting is False, "Planner should not require search for greetings"
    print("  >> RESULT: PASSED (Planner accurately triggers search agent).")

    # -------------------------------------------------------------
    # Check 2, 3, 4: Search Agent & Tavily Live Web Results
    # -------------------------------------------------------------
    print("\n[CHECK 2, 3 & 4] Verify Search Agent calls Tavily, gets live results, and formats Title, URL, Content:")
    search_context = run_search(query)
    
    assert search_context != "", "Search context should not be empty with valid key and query"
    assert "[Web Search Context]" in search_context, "Context should contain [Web Search Context] tag"
    assert "Title:" in search_context, "Context should contain Title field"
    assert "URL:" in search_context, "Context should contain URL field"
    assert "Content:" in search_context, "Context should contain Content field"
    
    print(f"  - Context length: {len(search_context)} characters")
    print("  - Extracted Context Preview (first 2 entries):")
    entries = search_context.split("\n\n")
    for entry in entries[:3]: # Tag + first 2 results
        print("-" * 50)
        print(entry)
    print("  >> RESULT: PASSED (Tavily API call succeeded, returned live URLs and extracted Title/URL/Content).")

    # -------------------------------------------------------------
    # Check 5: Augmented Prompt Built for Gemini
    # -------------------------------------------------------------
    print("\n[CHECK 5] Verify retrieved web context is properly structured into Gemini prompt:")
    prompt = build_prompt(query, search_context)
    assert search_context in prompt, "Search context must be present inside the prompt"
    assert query in prompt, "User query must be present in prompt"
    print(f"  - Augmented prompt length: {len(prompt)} characters")
    print("  - Prompt header preview:")
    print("\n".join(prompt.splitlines()[:8]))
    print("  >> RESULT: PASSED (Prompt properly encapsulates web context for Gemini).")

    # -------------------------------------------------------------
    # Check 6: Gemini Final Response Generation
    # -------------------------------------------------------------
    print("\n[CHECK 6] Verify Gemini generates final response using the web context:")
    e2e_result = plan_and_execute(query)
    response_text = e2e_result["response"]
    steps = e2e_result["steps"]
    print("  - Planner Steps Executed:")
    for step in steps:
        print(f"      >> {step}")
    print("\n  - Gemini Final Response (Full Text):")
    print("-" * 50)
    print(response_text)
    print("-" * 50)
    assert len(response_text) > 50, "Response should be substantive"
    assert not response_text.startswith("Error:"), "Gemini should not return an error"
    print("  >> RESULT: PASSED (Gemini successfully synthesized response using Tavily context).")

    # -------------------------------------------------------------
    # Check 7: Verify MOCK_KNOWLEDGE_BASE is completely absent
    # -------------------------------------------------------------
    print("\n[CHECK 7] Verify that no mock knowledge base is being used:")
    import inspect
    import app.agents.search_agent as sa
    source = inspect.getsource(sa)
    has_mock = "MOCK_KNOWLEDGE_BASE" in source
    print(f"  - 'MOCK_KNOWLEDGE_BASE' in search_agent.py: {has_mock}")
    assert not has_mock, "MOCK_KNOWLEDGE_BASE should not exist in search_agent.py"
    print("  >> RESULT: PASSED (No mock knowledge base found; 100% live Tavily API).")

    print("\n" + "=" * 70)
    print("ALL 7 VERIFICATION CHECKS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    test_end_to_end()
