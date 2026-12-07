import { useRef, useState } from "react";
import { api } from "../api.js";
import { Chips } from "../components/Chip.jsx";

export default function ProfilePage({ profile, onSaved, onReset }) {
  const [about, setAbout] = useState("");
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const fileInput = useRef(null);

  async function submit(e) {
    e.preventDefault();
    const form = new FormData();
    form.append("about", about);
    if (file) form.append("cv", file);
    setBusy(true);
    setError("");
    try {
      onSaved(await api("profile", { method: "POST", form }));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function reset() {
    if (!window.confirm("Remove your profile and all saved outreach?")) return;
    await api("profile", { method: "DELETE" });
    onReset();
  }

  return (
    <div className="page">
      <header className="page-head">
        <h1>{profile ? `Hi ${profile.name.split(" ")[0]}` : "Start with your background"}</h1>
        <p>
          {profile
            ? "These are the facts the tool uses to rank people and write your emails. Upload a new CV to change them."
            : "Upload your CV, or write a few lines. The tool pulls out your education, experience, projects and skills."}
        </p>
      </header>

      <div className="grid-2">
        <form className="panel" onSubmit={submit}>
          <h2>{profile ? "Replace your CV" : "Add your CV"}</h2>
          <button type="button" className={"drop" + (file ? " has-file" : "")} onClick={() => fileInput.current.click()}>
            {file ? file.name : "Choose a PDF (up to 5 MB)"}
          </button>
          <input ref={fileInput} type="file" accept=".pdf,application/pdf" hidden
                 onChange={(e) => setFile(e.target.files[0] || null)} />
          <label htmlFor="about">Or a few lines about you</label>
          <textarea id="about" rows={4} value={about} onChange={(e) => setAbout(e.target.value)}
                    placeholder="What you build, tools you use, what you want to learn" />
          {error && <p className="error" role="alert">{error}</p>}
          <div className="row">
            <button className="btn primary" disabled={busy || (!file && !about.trim())}>
              {busy ? "Reading…" : "Read my background"}
            </button>
            {profile && <button type="button" className="btn ghost" onClick={reset}>Remove profile</button>}
          </div>
        </form>

        {profile && (
          <section className="panel facts">
            <h2>What was found</h2>
            <dl>
              <dt>Name</dt><dd>{profile.name}</dd>
              {profile.email && <><dt>Email</dt><dd>{profile.email}</dd></>}
              {profile.education.length > 0 && (
                <><dt>Education</dt><dd>{profile.education.map((e) => <div key={e.institution}>{e.institution}<small>{e.detail}</small></div>)}</dd></>
              )}
              {profile.experience.length > 0 && (
                <><dt>Experience</dt><dd>{profile.experience.map((x) => <div key={x.line}>{x.role}<small>{x.company}</small></div>)}</dd></>
              )}
              {profile.projects.length > 0 && (
                <><dt>Projects</dt><dd>{profile.projects.map((p) => <div key={p.name}>{p.name}<small>{p.tagline}</small></div>)}</dd></>
              )}
              <dt>Skills</dt><dd><Chips items={profile.skills} /></dd>
              <dt>Interests</dt><dd><Chips items={profile.interests} tone="warm" /></dd>
            </dl>
          </section>
        )}
      </div>
    </div>
  );
}
