import { useEffect, useState } from "react";
import { api, STATUS_LABELS } from "../api.js";
import { Chip, Chips } from "../components/Chip.jsx";
import Score from "../components/Score.jsx";
import StatusBadge from "../components/StatusBadge.jsx";

const VERDICTS = {
  likely_valid: ["Likely valid", "good"],
  risky: ["Catch-all, unreliable", "warn"],
  invalid: ["Not valid", "bad"],
  unchecked: ["Mail server found", "plain"],
  dns_error: ["Lookup failed, try again", "warn"],
};

export default function PersonPage({ personId, onBack, onChanged, onTracker }) {
  const [info, setInfo] = useState(null);
  const [draft, setDraft] = useState({ subject: "", body: "" });
  const [dirty, setDirty] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [checks, setChecks] = useState(null);
  const [busy, setBusy] = useState("");

  async function load() {
    try {
      const detail = await api(`people/${personId}`);
      setInfo(detail);
      const d = await api(`people/${personId}/draft`, { method: "POST", json: {} });
      setDraft({ subject: d.subject, body: d.body });
    } catch (e) {
      setError(e.message);
    }
  }
  useEffect(() => { load(); }, [personId]); // eslint-disable-line react-hooks/exhaustive-deps

  const edit = (field) => (e) => { setDraft({ ...draft, [field]: e.target.value }); setDirty(true); setNotice(""); };

  async function run(label, fn) {
    setBusy(label); setError(""); setNotice("");
    try { await fn(); } catch (e) { setError(e.message); } finally { setBusy(""); }
  }

  const save = () => run("save", async () => {
    await api(`people/${personId}/draft`, { method: "PUT", json: draft });
    setDirty(false); setNotice("Draft saved."); onChanged();
    setInfo(await api(`people/${personId}`));
  });

  const rewrite = () => run("rewrite", async () => {
    if (dirty && !window.confirm("Replace your edits with a new draft?")) return;
    const d = await api(`people/${personId}/draft`, { method: "POST", json: { fresh: true } });
    setDraft({ subject: d.subject, body: d.body }); setDirty(true); setNotice("New draft written. Save it to keep it.");
  });

  const sendTest = () => run("send", async () => {
    const r = await api(`people/${personId}/send`, { method: "POST", json: draft });
    setDirty(false); setNotice(r.message); onChanged();
    setInfo(await api(`people/${personId}`));
  });

  const verify = () => run("verify", async () => setChecks(await api(`people/${personId}/verify`, { method: "POST" })));

  const setStatus = (status) => run("status", async () => {
    await api(`people/${personId}/status`, { method: "PATCH", json: { status } });
    onChanged(); setInfo(await api(`people/${personId}`));
  });

  if (!info) return <div className="page">{error ? <p className="error">{error}</p> : <p>Loading…</p>}</div>;
  const saved = info.outreach;
  const words = draft.body.trim().split(/\s+/).filter(Boolean).length;

  return (
    <div className="page">
      <button className="back" onClick={onBack}>Back to people</button>
      <div className="grid-person">
        <section className="stack">
          <div className="panel person-card">
            <div className="avatar" aria-hidden>{info.founder.name.split(" ").map((w) => w[0]).slice(0, 2).join("")}</div>
            <div>
              <h1>{info.founder.name}</h1>
              <p className="sub">{info.founder.role} at {info.company}</p>
            </div>
            <Score value={info.match.score} />
          </div>

          <div className="panel">
            <h2>Why this person</h2>
            <p>{info.match.reason}</p>
            <h3>Background</h3>
            <ul className="plain">{info.founder.background.map((b) => <li key={b}>{b}</li>)}</ul>
          </div>

          <div className="panel">
            <h2>{info.company}</h2>
            <p>{info.what}.</p>
            <p className="mute">{info.why}</p>
            <p className="mute">Based in {info.hq}. {info.others.length > 0 && <>Also founded by {info.others.join(", ")}.</>}</p>
            <Chips items={info.tags} />
            <p><a href={info.source} target="_blank" rel="noreferrer">Company website</a></p>
          </div>

          <div className="panel">
            <h2>Email address</h2>
            <p className="mute">Likely patterns for {info.domain}. Nothing is sent to these addresses.</p>
            <ul className="addresses">
              {info.email_candidates.map((a, i) => {
                const c = checks?.find((x) => x.address === a);
                const [label, tone] = c ? VERDICTS[c.verdict] : ["", ""];
                return <li key={a}><code>{a}</code>{c && <Chip tone={tone}>{label}</Chip>}</li>;
              })}
            </ul>
            <button className="btn" onClick={verify} disabled={busy === "verify"}>{busy === "verify" ? "Checking…" : "Check mail server"}</button>
          </div>
        </section>

        <section className="stack">
          <div className="panel editor">
            <div className="editor-head">
              <h2>Your email</h2>
              {saved && <StatusBadge status={saved.status} />}
            </div>
            <label htmlFor="subject">Subject</label>
            <input id="subject" value={draft.subject} onChange={edit("subject")} />
            <label htmlFor="body">Message <span className="mute">{words} words</span></label>
            <textarea id="body" rows={16} value={draft.body} onChange={edit("body")} />
            {error && <p className="error" role="alert">{error}</p>}
            {notice && <p className="notice" role="status">{notice}</p>}
            <div className="row">
              <button className="btn primary" onClick={save} disabled={!dirty || busy === "save"}>Save draft</button>
              <button className="btn" onClick={sendTest} disabled={busy === "send" || !draft.body.trim()}>Send test to myself</button>
              <button className="btn ghost" onClick={rewrite}>Write a new draft</button>
            </div>
          </div>

          {saved && (
            <div className="panel">
              <h2>What happened next</h2>
              <div className="row">
                <select value={saved.status} onChange={(e) => setStatus(e.target.value)} aria-label="Outreach status">
                  {Object.entries(STATUS_LABELS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
                <button className="btn ghost" onClick={onTracker}>Open outreach board</button>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
