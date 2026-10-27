# settings.py
# Loads environment variables from the .env file
# All config values are read from here — never from hardcoded strings

import os
from dotenv import load_dotenv

# Load the .env file into environment variables
load_dotenv()

# Gemini API key — must be set in .env
# Get your key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# The Gemini model we want to use
# Read from .env — falls back to gemini-2.5-flash if not set
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# Tavily Search API key — must be set in .env
# Get your free key from: https://tavily.com
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
