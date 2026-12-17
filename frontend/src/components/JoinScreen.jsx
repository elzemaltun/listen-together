import { useState } from "react";

import { MusicIcon } from "../icons.jsx";

// First screen: pick a name, then create a room or join one with its code.
export default function JoinScreen({ onCreate, onJoin, error }) {
  const [username, setUsername] = useState("");
  const [code, setCode] = useState("");

  const name = username.trim();
  const canJoin = name.length > 0 && code.length === 6;

  return (
    <main className="join">
      <div className="join-glow" aria-hidden="true" />
      <section className="join-card">
        <div className="brand brand-large">
          <span className="brand-mark"><MusicIcon /></span>
          Listen Together
        </div>
        <p className="join-subtitle">Same song, same second. Create a room or join your friends with a code.</p>

        <label className="field">
          <span className="field-label">Your name</span>
          <input
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="e.g. elzem"
            maxLength={30}
            autoFocus
          />
        </label>

        <button className="btn btn-primary btn-block" disabled={!name} onClick={() => onCreate(name)}>
          Create a room
        </button>

        <div className="divider"><span>or join one</span></div>

        <div className="join-row">
          <input
            className="code-input"
            value={code}
            onChange={(e) => setCode(e.target.value.toUpperCase().replace(/[^A-Z0-9]/g, ""))}
            placeholder="ROOM CODE"
            maxLength={6}
            aria-label="Room code"
          />
          <button className="btn btn-secondary" disabled={!canJoin} onClick={() => onJoin(code, name)}>
            Join
          </button>
        </div>

        {error && <p className="error" role="alert">{error}</p>}
      </section>
    </main>
  );
}
