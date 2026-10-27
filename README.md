# Humanizing Agentic AI

An intelligent multi-agent AI assistant system built with FastAPI, Google Gemini, Tavily Search, and React + Vite.

---

## 🌟 Architecture Overview

- **Frontend**: Modern React (v19) application built with Vite, Tailwind-inspired custom styles, real-time message streaming, and agent activity visualizations.
- **Backend**: FastAPI REST API orchestrating multi-agent collaboration:
  - **Planner Agent**: Analyzes intent and constructs execution steps.
  - **Specialist Agents**: Web search, reasoning, and synthesis agents using Google Gemini and Tavily.
  - **Humanizing / Persona Layer**: Formats responses into natural, empathetic, and engaging communication.

---

## 📁 Project Structure

```text
├── backend/
│   ├── app/
│   │   ├── agents/          # Specialized AI agents
│   │   ├── api/             # FastAPI endpoints (chat, health, etc.)
│   │   ├── config/          # Settings and environment configs
│   │   ├── orchestration/   # Multi-agent coordination and planner
│   │   ├── schemas/         # Pydantic data models
│   │   └── services/        # External services (Gemini, Tavily)
│   ├── .env.example         # Example environment configuration
│   ├── main.py              # Application entrypoint
│   └── requirements.txt     # Python dependencies
│
└── frontend/
    ├── src/                 # React components, styles, and hooks
    ├── public/              # Static assets
    ├── package.json         # Node.js dependencies
    └── vite.config.js       # Vite configuration with backend proxy
```

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python**: 3.10+
- **Node.js**: 18+ (tested on Node 24+)

### 2. Backend Setup
```bash
cd backend

# Create & activate a virtual environment (optional but recommended)
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env and supply your GEMINI_API_KEY and TAVILY_API_KEY

# Start backend server
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
* Backend API will be running at: `http://localhost:8000`
* Swagger docs available at: `http://localhost:8000/docs`

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```
* Frontend web app will be running at: `http://localhost:5173`
