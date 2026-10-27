// ChatArea.jsx
// The main chat window component.
// Contains: message list, agent status panel, and input box.

import { useState, useRef, useEffect } from "react";
import ChatMessage from "./ChatMessage";
import AgentStatus from "./AgentStatus";

// Suggestion chips shown on the welcome screen
const SUGGESTIONS = [
  "What is Agentic AI?",
  "Best places to visit in Goa",
  "Explain multi-agent systems",
  "What is machine learning?",
];

// Default (idle) state for the agent pipeline
const IDLE_STATUS = {
  planner:     "idle",
  searchAgent: "idle",
  llm:         "idle",
  response:    "idle",
};

function ChatArea({ messages, setMessages, onNewMessage }) {
  const [inputText, setInputText]     = useState("");   // Current text in the input box
  const [isLoading, setIsLoading]     = useState(false); // True while waiting for the API
  const [agentStatus, setAgentStatus] = useState(IDLE_STATUS); // Pipeline status
  const [errorMsg, setErrorMsg]       = useState("");   // Error message to show user

  // Ref to the bottom of the messages list — used to auto-scroll
  const messagesEndRef = useRef(null);

  // Synchronous ref lock to prevent duplicate/rapid submissions before React re-renders
  const isSubmittingRef = useRef(false);

  // Auto-scroll to the newest message whenever messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  // Simulate agent pipeline stages for the UI
  // In future milestones this will come from real backend WebSocket events
  async function simulateAgentPipeline() {
    setAgentStatus({ planner: "active", searchAgent: "idle", llm: "idle", response: "idle" });
    await delay(600);

    setAgentStatus({ planner: "active", searchAgent: "working", llm: "idle", response: "idle" });
    await delay(800);

    setAgentStatus({ planner: "active", searchAgent: "done", llm: "processing", response: "idle" });
    await delay(700);
  }

  function delay(ms) {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }

  // Send the user's message to the backend
  async function sendMessage(text) {
    // Guard against duplicate / concurrent submissions while a request is active
    if (isLoading || isSubmittingRef.current) {
      console.warn("[FRONTEND CHAT] Blocked duplicate message submission attempt (request already active).");
      return;
    }

    const trimmedText = text.trim();

    // Don't send if empty
    if (!trimmedText) {
      setErrorMsg("Please type a message before sending.");
      return;
    }

    // Acquire lock immediately (synchronous, before any state updates)
    isSubmittingRef.current = true;
    setErrorMsg("");

    // Add the user's message to the chat immediately
    const userMessage = {
      role: "user",
      content: trimmedText,
      timestamp: Date.now(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setInputText("");
    setIsLoading(true);

    // Notify parent to save this to history
    if (onNewMessage) {
      onNewMessage(trimmedText);
    }

    // Simulate pipeline stages in UI
    simulateAgentPipeline();

    console.log(`[FRONTEND CHAT] Sending 1 chat request to backend for message: "${trimmedText}"`);
    const startTime = Date.now();

    try {
      // Call our FastAPI backend
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmedText }),
      });

      console.log(`[FRONTEND CHAT] Response received from backend in ${Date.now() - startTime}ms (Status: ${response.status})`);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Server error");
      }

      const data = await response.json();

      // Add the AI's response to the chat
      const aiMessage = {
        role: "assistant",
        content: data.response,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, aiMessage]);

      // Mark pipeline as done
      setAgentStatus({ planner: "done", searchAgent: "done", llm: "done", response: "done" });

      // Reset to idle after 3 seconds
      setTimeout(() => setAgentStatus(IDLE_STATUS), 3000);

    } catch (error) {
      // Show error in chat as an AI message
      const errorMessage = {
        role: "assistant",
        content: `⚠️ Error: ${error.message}. Please check that the backend is running and your Gemini API key is set in the backend/.env file.`,
        timestamp: Date.now(),
      };
      setMessages((prev) => [...prev, errorMessage]);
      setAgentStatus(IDLE_STATUS);
    } finally {
      isSubmittingRef.current = false;
      setIsLoading(false);
    }
  }

  // Handle Enter key to send message (Shift+Enter = new line)
  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      if (!isLoading && !isSubmittingRef.current) {
        sendMessage(inputText);
      }
    }
  }

  return (
    <div className="main-content">
      {/* Chat header */}
      <div className="chat-header">
        <div>
          <div className="chat-header-title">
            <div className="header-icon">🤖</div>
            Humanizing AI Assistant
          </div>
          <div className="chat-header-subtitle">
            Powered by Gemini · Planner + Search Agent
          </div>
        </div>
        <div className="chat-header-badge">Online</div>
      </div>

      {/* Agent pipeline status bar */}
      <AgentStatus status={agentStatus} />

      {/* Messages area */}
      <div className="chat-messages">
        {messages.length === 0 ? (
          // Welcome screen — shown when no messages yet
          <div className="chat-welcome">
            <div className="chat-welcome-icon">🤖</div>
            <h2>Hello! I am Humanizing AI</h2>
            <p>
              I use a multi-agent pipeline (Planner → Search Agent → LLM)
              to answer your questions. Try one of these:
            </p>
            <div className="chat-welcome-suggestions">
              {SUGGESTIONS.map((s) => (
                <button
                  key={s}
                  className="suggestion-chip"
                  onClick={() => sendMessage(s)}
                  disabled={isLoading}
                >
                  {s}
                </button>
              ))}
            </div>
          </div>
        ) : (
          // Render all messages
          messages.map((msg, index) => (
            <ChatMessage key={index} message={msg} />
          ))
        )}

        {/* Loading indicator — shown while waiting for the AI */}
        {isLoading && (
          <div className="message-wrapper assistant">
            <div className="message-avatar ai-avatar">🤖</div>
            <div className="message-content">
              <span className="message-sender">Humanizing AI</span>
              <div className="message-bubble ai-bubble message-loading">
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
                <div className="loading-dot"></div>
              </div>
            </div>
          </div>
        )}

        {/* Invisible div at the bottom — scroll target */}
        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="chat-input-area">
        {/* Error message */}
        {errorMsg && (
          <p style={{ color: "#ef4444", fontSize: "12px", marginBottom: "8px" }}>
            ⚠️ {errorMsg}
          </p>
        )}

        <div className="chat-input-wrapper">
          <textarea
            className="chat-input"
            placeholder="Ask me anything... (Press Enter to send, Shift+Enter for new line)"
            value={inputText}
            onChange={(e) => {
              setInputText(e.target.value);
              setErrorMsg(""); // Clear error when user starts typing
            }}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={isLoading}
          />
          <button
            className="chat-send-btn"
            onClick={() => sendMessage(inputText)}
            disabled={isLoading || !inputText.trim()}
            title="Send message"
          >
            ➤
          </button>
        </div>
        <p className="chat-input-hint">
          Milestone 1 · Search Agent uses mock data · Real web search coming in Milestone 2
        </p>
      </div>
    </div>
  );
}

export default ChatArea;
