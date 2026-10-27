// AgentStatus.jsx
// Shows the current state of each agent in the pipeline
//
// STATUS VALUES:
//   idle       = agent is waiting, not doing anything
//   active     = agent is running / making decisions
//   working    = agent is fetching/processing data
//   processing = agent is generating output
//   done       = agent finished successfully
//
// NOTE (Milestone 1):
// The status is driven by frontend state — not real-time server events.
// When the user sends a message, we simulate the pipeline stages.
// In a future milestone, this could be replaced with WebSocket updates
// from the backend showing real agent activity.

// Map status values to human-readable labels
const STATUS_LABELS = {
  idle:       "Idle",
  active:     "Active",
  working:    "Working",
  processing: "Processing",
  done:       "Completed",
};

function AgentStatus({ status }) {
  // status = { planner, searchAgent, llm, response }
  // Each value is one of: idle | active | working | processing | done

  const agents = [
    { key: "planner",     label: "Planner",      icon: "🧭" },
    { key: "searchAgent", label: "Search Agent", icon: "🔍" },
    { key: "llm",         label: "LLM",          icon: "⚡" },
    { key: "response",    label: "Response",     icon: "✅" },
  ];

  return (
    <div className="agent-status-panel">
      <p className="agent-status-title">Agent Pipeline Status</p>
      <div className="agent-status-items">
        {agents.map((agent) => {
          const currentStatus = status[agent.key] || "idle";
          const isActive = currentStatus !== "idle";

          return (
            <div
              key={agent.key}
              className={`agent-status-item ${isActive ? "active-item" : ""}`}
            >
              <span>{agent.icon}</span>
              <span className={`status-dot ${currentStatus}`}></span>
              <span>{agent.label}</span>
              <span style={{ color: "#9ca3af", fontSize: "11px" }}>
                {STATUS_LABELS[currentStatus]}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default AgentStatus;
