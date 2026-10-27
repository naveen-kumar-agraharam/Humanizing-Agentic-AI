# main.py
# This is the entry point for our FastAPI backend.
# It creates the app, sets up CORS, and includes our routes.

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router

# Create the FastAPI application
app = FastAPI(
    title="Humanizing Agentic AI — Backend",
    description="Backend API for the multi-agent AI assistant (Milestone 1)",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing) setup
# This allows the React frontend (running on localhost:5173) to talk to
# our FastAPI backend (running on localhost:8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register our chat routes
# This includes GET /health and POST /api/chat
app.include_router(router)


# Root route — just a welcome message
@app.get("/")
def root():
    return {
        "message": "Humanizing Agentic AI — Backend is running!",
        "docs": "Visit /docs for the interactive API documentation"
    }
