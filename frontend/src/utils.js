// Small display helpers shared by the components.

export function formatTime(seconds) {
  const s = Math.max(0, Math.floor(seconds));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

// A stable colour for any text (a username or a track id).
// Multiplying by the "golden angle" spreads similar texts ("1", "2") far apart on the colour wheel.
export function hueFor(text) {
  let hash = 0;
  for (const char of text) hash = (hash * 31 + char.charCodeAt(0)) % 100003;
  return Math.round((hash * 137.508) % 360);
}

export function initials(name) {
  return name.slice(0, 2).toUpperCase();
}

// Votes needed to skip: more than half of the participants.
export function votesNeeded(participantCount) {
  return Math.floor(participantCount / 2) + 1;
}

// where the song is right now used by progress bar too
// the server stores snapshot: "at updated_at, the song was at position"
export function currentPosition(playback){
  if(!playback.is_playing) return playback.position;
  const now = Date.now() / 1000; // date.now() is in miliseconds, python's time.tim() in seconds
  return now - playback.updated_at + playback.position;
}