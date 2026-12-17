import { CloseIcon } from "../icons.jsx";
import { formatTime } from "../utils.js";
import Cover from "./Cover.jsx";

// "Up next": the room's shared queue, in play order.
export default function Queue({ trackIds, tracksById, onRemove }) {
  return (
    <section className="panel">
      <div className="panel-head">
        <h2>Up next</h2>
        <span className="panel-count">{trackIds.length} in queue</span>
      </div>

      {trackIds.length === 0 ? (
        <p className="empty">The queue is empty. Add a song from the library.</p>
      ) : (
        <ol className="track-list">
          {trackIds.map((id, index) => {
            const track = tracksById[id];
            if (!track) return null;
            return (
              <li key={`${id}-${index}`} className="track-row track-row-compact">
                <Cover trackId={id} size={36} />
                <div className="track-text">
                  <span className="track-title">{track.title}</span>
                  <span className="track-artist">{track.artist} · {formatTime(track.duration)}</span>
                </div>
                <button className="icon-btn icon-btn-quiet" onClick={() => onRemove(id)} title="Remove" aria-label={`Remove ${track.title}`}>
                  <CloseIcon />
                </button>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
