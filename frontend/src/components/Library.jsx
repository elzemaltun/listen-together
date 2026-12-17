import { PlusIcon } from "../icons.jsx";
import { formatTime } from "../utils.js";
import Cover from "./Cover.jsx";

// The catalogue: every song the app has, with a button to queue it.
export default function Library({ tracks, currentTrackId, onAdd }) {
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Library</h2>
        <span className="panel-count">{tracks.length} tracks</span>
      </div>

      <ol className="track-list">
        {tracks.map((track, index) => {
          const playing = track.id === currentTrackId;
          return (
            <li key={track.id} className={`track-row ${playing ? "is-playing" : ""}`}>
              <span className="track-index">{playing ? <span className="eq" aria-label="Playing"><i /><i /><i /></span> : index + 1}</span>
              <Cover trackId={track.id} size={40} />
              <div className="track-text">
                <span className="track-title">{track.title}</span>
                <span className="track-artist">{track.artist}</span>
              </div>
              <span className="track-time">{formatTime(track.duration)}</span>
              <button className="icon-btn" onClick={() => onAdd(track.id)} title="Add to queue" aria-label={`Add ${track.title} to queue`}>
                <PlusIcon />
              </button>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
