// HistoryPanel.jsx
// Right panel showing recent chat history
//
// NOTE (Milestone 1):
// History is stored in the parent component's state and passed as a prop.
// It is also saved to localStorage so it persists across page refreshes.
// In a future milestone, this can be moved to a database.

// Format a timestamp into a readable string like "2 min ago" or "3:45 PM"
function formatTime(timestamp) {
  const now = new Date();
  const then = new Date(timestamp);
  const diffMs = now - then;
  const diffMin = Math.floor(diffMs / 60000);

  if (diffMin < 1)  return "Just now";
  if (diffMin < 60) return `${diffMin} min ago`;

  // If it was earlier today, show the time
  return then.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

// Pick an icon based on what the chat was about
function getHistoryIcon(message) {
  const m = message.toLowerCase();
  if (m.includes("goa") || m.includes("trip") || m.includes("travel")) return "✈️";
  if (m.includes("ai") || m.includes("agent") || m.includes("ml"))     return "🤖";
  if (m.includes("code") || m.includes("python") || m.includes("program")) return "💻";
  if (m.includes("study") || m.includes("learn") || m.includes("explain"))  return "📚";
  return "💬";
}

function HistoryPanel({ history, onSelectHistory }) {
  return (
    <aside className="right-panel">
      {/* Panel header */}
      <div className="right-panel-header">
        <h3>🕐 Recent History</h3>
        <p>Your past conversations</p>
      </div>

      {/* History list */}
      <div className="history-list">
        {history.length === 0 ? (
          // Empty state — shown when no history exists yet
          <div className="history-empty">
            <div className="empty-icon">💭</div>
            <p>No conversations yet. Start chatting!</p>
          </div>
        ) : (
          history.map((item) => (
            <div
              key={item.id}
              className="history-item"
              onClick={() => onSelectHistory && onSelectHistory(item)}
            >
              <div className="history-icon">
                {getHistoryIcon(item.message)}
              </div>
              <div className="history-text">
                {/* Truncate long messages to fit the panel */}
                <div className="history-title">
                  {item.message.length > 40
                    ? item.message.slice(0, 40) + "..."
                    : item.message}
                </div>
                <div className="history-time">{formatTime(item.timestamp)}</div>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Footer note */}
      <div className="right-panel-footer">
        <p>💡 History is saved locally in your browser (localStorage).</p>
      </div>
    </aside>
  );
}

export default HistoryPanel;
