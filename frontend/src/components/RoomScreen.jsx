import Library from "./Library.jsx";
import NowPlaying from "./NowPlaying.jsx";
import PlayerBar from "./PlayerBar.jsx";
import Queue from "./Queue.jsx";
import RoomHeader from "./RoomHeader.jsx";
import AudioPlayer from "./AudioPlayer.jsx";

// The room page: puts the header, library, queue and player together.
export default function RoomScreen({ room, catalogue, me, connected, position, actions }) {
  const tracksById = Object.fromEntries(catalogue.map((track) => [track.id, track]));
  const current = tracksById[room.playback.track_id];

  return (
    <div className="room">
      <RoomHeader
        code={room.code}
        host={room.host}
        participants={room.participants}
        me={me}
        connected={connected}
      />

      <NowPlaying
        track={current}
        isPlaying={room.playback.is_playing}
        listeners={room.participants.length}
      />

      <AudioPlayer
        track={current}
        playback={room.playback}
        onEnded={actions.trackEnded}
      />

      <main className="room-grid">
        <Library tracks={catalogue} currentTrackId={room.playback.track_id} onAdd={actions.addToQueue} />
        <Queue trackIds={room.queue} tracksById={tracksById} onRemove={actions.removeFromQueue} />
      </main>

      <PlayerBar
        track={current}
        isPlaying={room.playback.is_playing}
        playback={room.playback}
        votes={room.votes_to_skip.length}
        participantCount={room.participants.length}
        hasVoted={room.votes_to_skip.includes(me)}
        onPlay={actions.play}
        onPause={actions.pause}
        onSkip={actions.skip}
        onVote={actions.voteSkip}
      />
    </div>
  );
}
