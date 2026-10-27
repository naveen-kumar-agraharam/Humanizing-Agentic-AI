# search_agent.py
# The Search Agent is responsible for retrieving live, up-to-date information
# from the web based on the user's query using the Tavily Search API.
#
# HOW IT WORKS:
#   1. Read TAVILY_API_KEY from the environment (loaded from backend/.env).
#   2. Validate the key (ensure it exists and is not a default placeholder).
#   3. Initialize the TavilyClient.
#   4. Query Tavily for relevant web results.
#   5. Extract title, URL, and content snippet for each result.
#   6. Format results into structured [Web Search Context].
#   7. Return the context string to the planner (or empty string if search fails).

import os
from dotenv import load_dotenv
from tavily import TavilyClient
from tavily.errors import (
    InvalidAPIKeyError,
    MissingAPIKeyError,
    UsageLimitExceededError,
    BadRequestError
)

# Load environment variables from .env
load_dotenv()


def run_search(query: str) -> str:
    """
    Search the live web using Tavily Search API and format the results.

    Args:
        query: The user's search query (their message or search question)

    Returns:
        A structured string containing web search results with title, URL,
        and content, or an empty string if search fails or finds nothing.
    """
    # Guard against empty query
    if not query or not query.strip():
        return ""

    # Refresh environment variables so newly added keys are detected immediately
    load_dotenv()
    api_key = os.getenv("TAVILY_API_KEY", "").strip()

    # Step 1: Validate that the API key is present and configured
    if not api_key or api_key == "your_tavily_api_key_here":
        print("[SEARCH AGENT WARNING] TAVILY_API_KEY is not set or still has the placeholder value in backend/.env.")
        print("[SEARCH AGENT] Falling back to LLM internal knowledge.")
        return ""

    # Step 2: Initialize TavilyClient and perform search
    try:
        client = TavilyClient(api_key=api_key)

        # Call Tavily Search API:
        # - query: search string
        # - max_results: top 5 relevant search hits
        # - search_depth: 'basic' for fast and accurate results
        response = client.search(
            query=query.strip(),
            search_depth="basic",
            max_results=5,
            include_answer=False,
            include_raw_content=False
        )

        results = response.get("results", [])

        # If no results found, return empty string so LLM uses its own knowledge
        if not results:
            print(f"[SEARCH AGENT] No search results found for query: '{query}'")
            return ""

        # Step 3: Format the retrieved results into clean text context
        formatted_chunks = ["[Web Search Context]"]
        for item in results:
            title = item.get("title", "No Title").strip()
            url = item.get("url", "No URL").strip()
            content = item.get("content", "").strip()

            result_text = (
                f"Title: {title}\n"
                f"URL: {url}\n"
                f"Content: {content}"
            )
            formatted_chunks.append(result_text)

        search_context = "\n\n".join(formatted_chunks)
        print(f"[SEARCH AGENT SUCCESS] Retrieved {len(results)} live web results from Tavily.")
        return search_context

    except InvalidAPIKeyError:
        print("[SEARCH AGENT ERROR] Invalid Tavily API key provided in backend/.env.")
        return ""

    except MissingAPIKeyError:
        print("[SEARCH AGENT ERROR] Tavily API key is missing.")
        return ""

    except UsageLimitExceededError:
        print("[SEARCH AGENT ERROR] Tavily API quota or rate limit exceeded.")
        return ""

    except BadRequestError as e:
        print(f"[SEARCH AGENT ERROR] Bad request to Tavily API: {e}")
        return ""

    except Exception as e:
        # Catch network timeouts, connection drops, or other unexpected errors
        # Never crash the FastAPI server; return empty string as fallback
        error_name = type(e).__name__
        print(f"[SEARCH AGENT ERROR] Web search failed ({error_name}): {e}")
        return ""
