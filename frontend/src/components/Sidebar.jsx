const ITEMS = [
  { id: "profile", label: "Your background", hint: "CV and facts" },
  { id: "matches", label: "People", hint: "Ranked founders" },
  { id: "tracker", label: "Outreach", hint: "What happened next" },
];

export default function Sidebar({ active, onChange, ready, tracked }) {
  return (
    <aside className="sidebar">
      <div className="brand">Reachout</div>
      <nav>
        {ITEMS.map((item, i) => {
          const locked = item.id !== "profile" && !ready;
          return (
            <button
              key={item.id}
              className={"nav-item" + (active === item.id ? " on" : "")}
              disabled={locked}
              onClick={() => onChange(item.id)}
            >
              <span className="nav-step">{i + 1}</span>
              <span>
                <strong>{item.label}</strong>
                <small>{item.id === "tracker" && tracked ? `${tracked} saved` : item.hint}</small>
              </span>
            </button>
          );
        })}
      </nav>
      <p className="side-note">Test sends go to your own address only. Nothing is ever sent to a founder.</p>
    </aside>
  );
}
