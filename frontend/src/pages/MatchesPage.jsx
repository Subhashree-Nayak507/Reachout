import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Chips } from "../components/Chip.jsx";
import Score from "../components/Score.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

export default function MatchesPage({ onOpen }) {
  const [rows, setRows] = useState(null);
  const [meta, setMeta] = useState(null);
  const [q, setQ] = useState("");
  const [tag, setTag] = useState("");
  const [error, setError] = useState("");

  useEffect(() => { api("meta").then(setMeta).catch(() => {}); }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      api(`matches?q=${encodeURIComponent(q)}&tag=${encodeURIComponent(tag)}`)
        .then((r) => { setRows(r); setError(""); })
        .catch((e) => setError(e.message));
    }, 150);
    return () => clearTimeout(t);
  }, [q, tag]);

  return (
    <div className="page">
      <header className="page-head">
        <h1>People worth writing to</h1>
        <p>
          {meta ? `${meta.founders} founders at ${meta.startups} Indian startups, ` : ""}
          ranked by how closely their company matches your skills, projects and interests.
        </p>
      </header>

      <div className="filters">
        <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search a company or person" aria-label="Search" />
        <select value={tag} onChange={(e) => setTag(e.target.value)} aria-label="Filter by tag">
          <option value="">All areas</option>
          {meta?.tags.map((t) => <option key={t} value={t}>{t}</option>)}
        </select>
      </div>

      {error && <p className="error" role="alert">{error}</p>}
      {rows && rows.length === 0 && <p className="empty">No one matches that search. Clear the filter to see everyone.</p>}

      <ul className="people">
        {rows?.map((r) => (
          <li key={r.person_id}>
            <button className="person-row" onClick={() => onOpen(r.person_id)}>
              <Score value={r.score} />
              <div className="person-main">
                <div className="person-title">
                  <strong>{r.founder}</strong>
                  <span>{r.role}, {r.company}</span>
                  <StatusBadge status={r.status} />
                </div>
                <p className="reason">{r.reason}</p>
                <Chips items={r.tags.slice(0, 6)} />
              </div>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
