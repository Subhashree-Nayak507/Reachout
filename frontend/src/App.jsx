import { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import Sidebar from "./components/Sidebar.jsx";
import MatchesPage from "./pages/MatchesPage.jsx";
import PersonPage from "./pages/PersonPage.jsx";
import ProfilePage from "./pages/ProfilePage.jsx";
import TrackerPage from "./pages/TrackerPage.jsx";

function readHash() {
  const [view, id] = location.hash.replace(/^#\/?/, "").split("/");
  return { view: view || "profile", id: id ? decodeURIComponent(id) : null };
}

export default function App() {
  const [route, setRoute] = useState(readHash);
  const [profile, setProfile] = useState(undefined);
  const [tracked, setTracked] = useState(0);

  const go = useCallback((view, id) => {
    location.hash = id ? `/${view}/${encodeURIComponent(id)}` : `/${view}`;
  }, []);

  useEffect(() => {
    const onHash = () => setRoute(readHash());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  useEffect(() => {
    api("profile").then((p) => setProfile(p.name ? p : null)).catch(() => setProfile(null));
  }, []);

  const refreshTracked = useCallback(
    () => api("outreach").then((rows) => setTracked(rows.length)).catch(() => {}),
    []
  );
  useEffect(() => { if (profile) refreshTracked(); }, [profile, refreshTracked]);

  if (profile === undefined) return <div className="boot">Loading…</div>;

  const ready = Boolean(profile);
  const view = ready ? route.view : "profile";
  const active = view === "person" ? "matches" : view;

  return (
    <div className="shell">
      <Sidebar active={active} onChange={(v) => go(v)} ready={ready} tracked={tracked} />
      <main className="main">
        {view === "profile" && (
          <ProfilePage profile={profile} onSaved={(p) => { setProfile(p); go("matches"); }}
                       onReset={() => { setProfile(null); setTracked(0); go("profile"); }} />
        )}
        {view === "matches" && <MatchesPage onOpen={(id) => go("person", id)} />}
        {view === "person" && route.id && (
          <PersonPage key={route.id} personId={route.id} onBack={() => go("matches")}
                      onChanged={refreshTracked} onTracker={() => go("tracker")} />
        )}
        {view === "tracker" && <TrackerPage onOpen={(id) => go("person", id)} onChanged={refreshTracked} />}
      </main>
    </div>
  );
}
