import { useState } from "react";

import { CheckIcon, CopyIcon, MusicIcon } from "../icons.jsx";
import { hueFor, initials } from "../utils.js";

// Top bar: app name, the room code (click to copy) and who is in the room.
export default function RoomHeader({ code, host, participants, me, connected }) {
  const [copied, setCopied] = useState(false);

  async function copyCode() {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // Clipboard can be unavailable (e.g. plain http on another computer); ignore.
    }
  }

  return (
    <header className="room-header">
      <div className="brand">
        <span className="brand-mark"><MusicIcon /></span>
        <span className="brand-text">Listen Together</span>
      </div>

      <button className="code-chip" onClick={copyCode} title="Copy room code">
        <span className="code-chip-label">Room</span>
        <span className="code-chip-code">{code}</span>
        {copied ? <CheckIcon width={16} height={16} /> : <CopyIcon width={16} height={16} />}
      </button>

      <div className="header-right">
        <span className={`status-dot ${connected ? "online" : "offline"}`} title={connected ? "Live" : "Reconnecting…"} />
        <ul className="avatars" aria-label={`${participants.length} listening`}>
          {participants.map((name) => (
            <li
              key={name}
              className={`avatar ${name === me ? "avatar-me" : ""}`}
              style={{ "--hue": hueFor(name) }}
              title={name === host ? `${name} (host)` : name}
            >
              {initials(name)}
            </li>
          ))}
        </ul>
      </div>
    </header>
  );
}
