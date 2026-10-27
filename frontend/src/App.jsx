// App.jsx
// Root component — puts together Sidebar, ChatArea, and HistoryPanel
// Also manages:
//   - The list of chat messages (shared state)
//   - The conversation history (saved to localStorage)

import { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import ChatArea from "./components/ChatArea";
import HistoryPanel from "./components/HistoryPanel";
import "./index.css";

// localStorage key for saving history
const HISTORY_KEY = "humanizing_ai_history";

// Load existing history from localStorage when the app starts
function loadHistory() {
  try {
    const saved = localStorage.getItem(HISTORY_KEY);
    return saved ? JSON.parse(saved) : [];
  } catch {
    return [];
  }
}

function App() {
  // All chat messages for the current session
  const [messages, setMessages] = useState([]);

  // History list shown in the right panel (persisted in localStorage)
  const [history, setHistory] = useState(loadHistory);

  // Save history to localStorage every time it changes
  useEffect(() => {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history));
  }, [history]);

  // Called when the user sends a new message
  // Adds an entry to the history panel
  function handleNewMessage(userMessage) {
    const newEntry = {
      id:        Date.now(),
      message:   userMessage,
      timestamp: Date.now(),
    };
    // Add to the front of the list (most recent first), keep only last 20
    setHistory((prev) => [newEntry, ...prev].slice(0, 20));
  }

  // Clear everything and start a fresh chat
  function handleNewChat() {
    setMessages([]);
  }

  return (
    <div className="app-container">
      {/* Left sidebar */}
      <Sidebar onNewChat={handleNewChat} />

      {/* Main chat area */}
      <ChatArea
        messages={messages}
        setMessages={setMessages}
        onNewMessage={handleNewMessage}
      />

      {/* Right history panel */}
      <HistoryPanel
        history={history}
        onSelectHistory={null} // Future: clicking history loads that conversation
      />
    </div>
  );
}

export default App;
