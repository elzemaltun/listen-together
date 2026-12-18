import { PauseIcon, PlayIcon, SkipIcon, VoteIcon } from "../icons.jsx";
import { formatTime, votesNeeded, currentPosition } from "../utils.js";
import Cover from "./Cover.jsx";
import { useEffect, useState } from "react";

// Bottom bar: what is playing, the controls, progress and skip votes.
// `position` is the current second in the song; computing it live is part of syncing.
export default function PlayerBar({
  track, isPlaying, votes, participantCount, hasVoted,
  onPlay, onPause, onSkip, onVote, playback
}) {
  const [position, setPosition] = useState(currentPosition(playback));

  useEffect(() => {
    setPosition(currentPosition(playback));
    if (!playback.is_playing) return; // if paused, the bar stays still
    const timer = setInterval(() => setPosition(currentPosition(playback)), 500);
    return () => clearInterval(timer);
  }, [playback]);

  const duration = track?.duration ?? 0;
  const progress = duration ? Math.min(100, (position / duration) * 100) : 0;
  const needed = votesNeeded(participantCount);

  return (
    <footer className="player">
      <div className="now-playing">
        <Cover trackId={track?.id} size={56} />
        <div className="track-text">
          <span className="track-title">{track ? track.title : "Nothing playing"}</span>
          <span className="track-artist">{track ? track.artist : "Add songs to the queue and press play"}</span>
        </div>
      </div>

      <div className="player-center">
        <div className="controls">
          <button
            className="play-btn"
            onClick={isPlaying ? onPause : onPlay}
            aria-label={isPlaying ? "Pause" : "Play"}
          >
            {isPlaying ? <PauseIcon width={22} height={22} /> : <PlayIcon width={22} height={22} />}
          </button>
          <button className="icon-btn" onClick={onSkip} disabled={!track} title="Skip now" aria-label="Skip">
            <SkipIcon />
          </button>
        </div>
        <div className="progress">
          <span className="progress-time">{formatTime(position)}</span>
          <div className="progress-track"><div className="progress-fill" style={{ width: `${progress}%` }} /></div>
          <span className="progress-time">{formatTime(duration)}</span>
        </div>
      </div>

      <div className="player-right">
        <button
          className={`vote-btn ${hasVoted ? "voted" : ""}`}
          onClick={onVote}
          disabled={!track || hasVoted}
          title={hasVoted ? "You voted to skip" : "Vote to skip"}
        >
          <VoteIcon />
          <span>{hasVoted ? "Voted" : "Vote skip"}</span>
          <span className="vote-count">{votes}/{needed}</span>
        </button>
      </div>
    </footer>
  );
}
