// ChatMessage.jsx
// Renders a single chat message bubble.
// Used for both user messages and AI responses.

import { marked } from "marked";

// Configure marked to convert line breaks and support GitHub Flavored Markdown
marked.setOptions({
  breaks: true,
  gfm: true,
});

// Format timestamp to "3:45 PM" style
function formatMessageTime(timestamp) {
  return new Date(timestamp).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function ChatMessage({ message }) {
  // message = { role: "user" | "assistant", content: string, timestamp: number }
  const isUser = message.role === "user";

  return (
    <div className={`message-wrapper ${isUser ? "user" : "assistant"}`}>
      {/* Avatar */}
      <div className={`message-avatar ${isUser ? "user-avatar" : "ai-avatar"}`}>
        {isUser ? "👤" : "🤖"}
      </div>

      {/* Message content */}
      <div className="message-content">
        <span className="message-sender">
          {isUser ? "You" : "Humanizing AI"}
        </span>

        <div className={`message-bubble ${isUser ? "user-bubble" : "ai-bubble"}`}>
          {isUser ? (
            message.content
          ) : (
            <div
              className="markdown-body"
              dangerouslySetInnerHTML={{
                __html: marked.parse(message.content || ""),
              }}
            />
          )}
        </div>

        <span className="message-time">
          {formatMessageTime(message.timestamp)}
        </span>
      </div>
    </div>
  );
}

export default ChatMessage;
