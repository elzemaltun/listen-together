import { hueFor } from "../utils.js";
import Cover from "./Cover.jsx";

// Large section at the top of the room showing the current song.
export default function NowPlaying({ track, isPlaying, listeners }) {
  const status = !track ? "Nothing playing" : isPlaying ? "Now playing" : "Paused";

  return (
    <section className="hero" style={{ "--hue": hueFor(track?.id ?? "none") }}>
      <Cover trackId={track?.id} size={140} />
      <div className="hero-text">
        <span className="eyebrow">{status}</span>
        <h1 className="hero-title">{track ? track.title : "Pick a song to start"}</h1>
        <p className="hero-meta">
          {track ? `${track.artist} · ` : ""}
          {listeners} {listeners === 1 ? "person" : "people"} listening
        </p>
      </div>
    </section>
  );
}
