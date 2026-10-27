// Sidebar.jsx
// Left sidebar navigation for the AI assistant dashboard

// Menu items for the sidebar
// 'active' = current page, 'placeholder' = not yet implemented
const NAV_ITEMS = [
  { id: "chat",      icon: "💬", label: "New Chat",     active: true },
  { id: "history",   icon: "🕐", label: "Chat History", badge: null },
  { id: "agents",    icon: "🤖", label: "Agents",       badge: "1" },
  { id: "documents", icon: "📄", label: "Documents",    placeholder: true },
  { id: "memory",    icon: "🧠", label: "Memory",       placeholder: true },
  { id: "settings",  icon: "⚙️", label: "Settings",    placeholder: true },
];

function Sidebar({ onNewChat }) {
  return (
    <aside className="sidebar">
      {/* Logo / Brand */}
      <div className="sidebar-logo">
        <div className="logo-icon">🤖</div>
        <h1>Humanizing AI</h1>
        <span>Multi-Agent Assistant</span>
      </div>

      {/* New Chat button */}
      <button className="sidebar-new-chat" onClick={onNewChat}>
        ✨ New Chat
      </button>

      {/* Navigation links */}
      <p className="sidebar-section-label">Navigation</p>
      <ul className="sidebar-nav">
        {NAV_ITEMS.map((item) => (
          <li key={item.id} className={item.active ? "active" : ""}>
            <button>
              <span className="nav-icon">{item.icon}</span>
              {item.label}
              {/* Show badge if the item has one (e.g. "1 agent active") */}
              {item.badge && (
                <span className="nav-badge">{item.badge}</span>
              )}
              {/* Show placeholder tag for unimplemented features */}
              {item.placeholder && (
                <span className="sidebar-placeholder-tag">soon</span>
              )}
            </button>
          </li>
        ))}
      </ul>

      {/* Footer info */}
      <div className="sidebar-footer">
        <span className="milestone-badge">📍 Milestone 1</span>
      </div>
    </aside>
  );
}

export default Sidebar;
