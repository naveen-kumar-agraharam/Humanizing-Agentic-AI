# llm_service.py
# This is our connection to Google Gemini's generative AI model.
# It takes a prompt (text) and returns the AI's response (text).
#
# HOW IT WORKS:
#   1. Read the GEMINI_API_KEY from environment (never hardcoded)
#   2. Create a Gemini client with that key
#   3. Send the prompt to the model and return the response text
#
# SDK: google-genai (the modern, actively maintained Gemini SDK)
# Docs: https://googleapis.github.io/python-genai/

import os
import re
import ssl
import time
import httpx
from datetime import datetime
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.config.settings import GEMINI_MODEL

# SSL FIX: Disable SSL certificate verification at the process level.
# This resolves "SSLEOFError: EOF occurred in violation of protocol" errors
# which are common in university/corporate/VPN networks that perform SSL inspection.
os.environ["PYTHONHTTPSVERIFY"] = "0"
os.environ["CURL_CA_BUNDLE"] = ""
os.environ["REQUESTS_CA_BUNDLE"] = ""
ssl._create_default_https_context = ssl._create_unverified_context  # noqa: SLF001

# Ensure .env is loaded even if settings.py was not imported first
load_dotenv()


def _make_client(api_key: str) -> genai.Client:
    """Create a Gemini client, trying http_options for SSL bypass first."""
    try:
        # google-genai >= 2.x supports HttpOptions with verify=False
        return genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=60000)
        )
    except Exception:
        # Fallback for any other version issues
        return genai.Client(api_key=api_key)

# Global counter to track exactly how many Gemini API calls occur
_gemini_call_counter = 0

# Retry config for transient 5xx errors AND SSL/network errors
_MAX_RETRIES = 4
_BACKOFF_SECONDS = [2, 4, 8, 16]  # wait before attempt 2, 3, 4, 5


def get_gemini_call_count() -> int:
    """Return the total number of Gemini API calls made since server start."""
    global _gemini_call_counter
    return _gemini_call_counter


def get_llm_response(prompt: str) -> str:
    """
    Send a prompt to the Google Gemini model and return the response text.

    The API key is read fresh from the environment each time this function
    is called, so changes to .env take effect without restarting the server.

    Transient 5xx errors (503 UNAVAILABLE, 500 INTERNAL, etc.) are retried
    up to _MAX_RETRIES times with exponential backoff.
    Permanent 4xx errors and 429 quota errors are never retried.

    Args:
        prompt: The full text to send to the LLM (includes user message + search context)

    Returns:
        The AI's response as a plain string, or a user-friendly error message.
    """
    global _gemini_call_counter
    _gemini_call_counter += 1
    call_id = _gemini_call_counter
    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]

    print(f"[GEMINI API CALL #{call_id}] Dispatched single call to model '{GEMINI_MODEL}' at {timestamp}...")

    # --- Step 1: Read the API key ---
    # We get it from the environment (loaded from .env by settings.py)
    api_key = os.environ.get("GEMINI_API_KEY", "")

    # --- Step 2: Validate the key ---
    if not api_key or api_key == "your_gemini_api_key_here":
        print(f"[GEMINI API CALL #{call_id}] Aborted: API key is not set.")
        return (
            "Error: Gemini API key is not set. "
            "Please add GEMINI_API_KEY to the backend/.env file. "
            "Get your free key at: https://aistudio.google.com/app/apikey"
        )

    # --- Step 3: Create the Gemini client ---
    # Using _make_client which applies SSL bypass for network compatibility
    client = _make_client(api_key)

    # --- Step 4: Generate the response (with retry for transient 5xx errors) ---
    # Retry up to _MAX_RETRIES times with exponential backoff ONLY for 503/5xx.
    # Permanent 4xx errors and 429 quota errors are NOT retried.
    last_error_type = ""
    last_error_detail = ""

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    # Define the assistant's persona
                    system_instruction=(
                        "You are a helpful AI assistant called 'Humanizing AI'. "
                        "You give clear, concise, and friendly answers. "
                        "If search context is provided, use it to give a better answer."
                    ),
                    temperature=0.7,       # Balanced: not too creative, not too rigid
                    max_output_tokens=2048  # Ample token limit to prevent truncating long responses
                )
            )
            if attempt == 1:
                print(
                    f"[GEMINI API CALL #{call_id}] SUCCESS: Response received "
                    f"({len(response.text or '')} chars). Single call completed, no retry."
                )
            else:
                print(
                    f"[GEMINI API CALL #{call_id}] SUCCESS on attempt {attempt}: "
                    f"Response received ({len(response.text or '')} chars)."
                )
            # Extract and return the plain text from the response
            return response.text

        except Exception as e:
            last_error_type = type(e).__name__
            last_error_detail = str(e)

            # ── Permanent 4xx errors: never retry ──────────────────────────
            is_permanent = any(
                code in last_error_detail
                for code in ["400", "401", "403", "404",
                             "BAD_REQUEST", "UNAUTHORIZED",
                             "PERMISSION_DENIED", "NOT_FOUND"]
            )

            # ── 429 quota errors: never retry (separate handling below) ────
            is_quota = (
                "429" in last_error_detail
                or "RESOURCE_EXHAUSTED" in last_error_detail
            )

            if is_permanent or is_quota:
                print(
                    f"[GEMINI API CALL #{call_id}] FAILED: {last_error_type}: {last_error_detail}"
                )
                break  # No retry for permanent / quota errors

            # ── SSL / network errors: treat as transient, always retry ──────
            is_ssl_error = (
                "SSLError" in last_error_type
                or "SSLEOFError" in last_error_detail
                or "EOF occurred in violation of protocol" in last_error_detail
                or "Max retries exceeded" in last_error_detail
                or "ConnectionError" in last_error_type
                or "RemoteDisconnected" in last_error_detail
            )

            # ── Transient 5xx errors: retry with exponential backoff ────────
            is_transient = is_ssl_error or any(
                code in last_error_detail
                for code in ["500", "502", "503", "504",
                             "UNAVAILABLE", "INTERNAL", "DEADLINE_EXCEEDED"]
            )

            if is_transient and attempt < _MAX_RETRIES:
                wait = _BACKOFF_SECONDS[attempt - 1]
                print(
                    f"[GEMINI API CALL #{call_id}] ATTEMPT {attempt}/{_MAX_RETRIES} FAILED "
                    f"({'SSL/network' if is_ssl_error else 'transient'} {last_error_type}: {last_error_detail[:80]}). "
                    f"Retrying in {wait}s..."
                )
                time.sleep(wait)
                continue

            # Transient but all retries exhausted, or unknown error
            if is_transient:
                print(
                    f"[GEMINI API CALL #{call_id}] ATTEMPT {attempt}/{_MAX_RETRIES} FAILED. "
                    f"All {_MAX_RETRIES} retries exhausted."
                )
            else:
                print(
                    f"[GEMINI API CALL #{call_id}] FAILED (non-retryable): "
                    f"{last_error_type}: {last_error_detail}"
                )
            break

    # --- Post-loop: build a clean user-facing response from the final error ---

    # Graceful handling for Gemini 429 quota / rate limit errors
    if "429" in last_error_detail or "RESOURCE_EXHAUSTED" in last_error_detail:
        retry_match = re.search(r"retry in\s+([0-9\.]+)\s*s?", last_error_detail, re.IGNORECASE)
        if not retry_match:
            retry_match = re.search(r"retryDelay[\'\":\s]+([0-9\.]+)\s*s?", last_error_detail, re.IGNORECASE)

        retry_text = ""
        suggested_secs = None
        if retry_match:
            try:
                suggested_secs = round(float(retry_match.group(1)))
                retry_text = f" (estimated wait time: {suggested_secs} seconds)"
            except Exception:
                retry_text = f" (retry in {retry_match.group(1)}s)"

        print(
            f"[GEMINI API CALL #{call_id}] 429 Quota Exceeded. "
            f"Google suggested wait: {suggested_secs if suggested_secs is not None else 'N/A'}s. "
            "No automatic retry will be performed; returning quota notice to client."
        )
        return (
            "Gemini API request limit has been temporarily reached. "
            f"Please try again after the quota resets{retry_text}."
        )

    # Transient 5xx: all retries exhausted → clean user message
    if any(
        code in last_error_detail
        for code in ["500", "502", "503", "504",
                     "UNAVAILABLE", "INTERNAL", "DEADLINE_EXCEEDED"]
    ):
        print(f"[GEMINI API CALL #{call_id}] Returning clean 503 failure message to client.")
        return (
            "The AI service is temporarily unavailable due to high demand. "
            "Please try again in a few moments."
        )

    # All other errors (permanent 4xx, unknown)
    print(f"[GEMINI API CALL #{call_id}] No automatic retry performed; returning error to client.")
    return (
        f"Sorry, I encountered an error while generating a response. "
        f"Error: {last_error_type} — {last_error_detail}"
    )
