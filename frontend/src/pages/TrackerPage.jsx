import { useEffect, useState } from "react";
import { api, STATUS_LABELS, timeAgo } from "../api.js";

const COLUMNS = Object.keys(STATUS_LABELS);

export default function TrackerPage({ onOpen, onChanged }) {
  const [rows, setRows] = useState(null);
  const [error, setError] = useState("");

  const load = () => api("outreach").then(setRows).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  async function move(row, status) {
    try {
      await api(`people/${row.person_id}/status`, { method: "PATCH", json: { status } });
      await load();
      onChanged();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="page wide">
      <header className="page-head">
        <h1>Outreach</h1>
        <p>Everyone you have saved a draft for. Change the status when something happens.</p>
      </header>
      {error && <p className="error" role="alert">{error}</p>}
      {rows && rows.length === 0 && (
        <p className="empty">Nothing here yet. Open a person, then save a draft or send a test to see them on this board.</p>
      )}
      {rows && rows.length > 0 && (
        <div className="board">
          {COLUMNS.map((col) => {
            const items = rows.filter((r) => r.status === col);
            return (
              <section key={col} className="column" aria-label={STATUS_LABELS[col]}>
                <h2>{STATUS_LABELS[col]} <span>{items.length}</span></h2>
                {items.map((r) => (
                  <article key={r.person_id} className="card">
                    <button className="link" onClick={() => onOpen(r.person_id)}>
                      <strong>{r.founder}</strong>
                      <span>{r.company}</span>
                    </button>
                    <small>{timeAgo(r.updated)}</small>
                    <select value={r.status} onChange={(e) => move(r, e.target.value)} aria-label={`Status for ${r.founder}`}>
                      {COLUMNS.map((c) => <option key={c} value={c}>{STATUS_LABELS[c]}</option>)}
                    </select>
                  </article>
                ))}
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
