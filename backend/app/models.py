"""Data shapes used across the application."""

from dataclasses import dataclass, field

class VersionConflict(Exception):
    # docstring is not a comment, the text below can be seen by python
    """Raised by a store when someone else saved the room after we read it."""

@dataclass
class Track:
    id: str
    title: str
    artist: str
    duration: int # in seconds
    file_path: str

@dataclass
class Playback:
    track_id: str | None = None
    is_playing: bool = False
    position: float = 0.0 # in seconds in the song
    updated_at: float = 0.0 # timestamp in seconds when the position was last saved

@dataclass
class Room:
    code: str
    host: str
    participants: list[str] = field(default_factory=list)
    queue: list[str] = field(default_factory=list) # holds only track ids
    playback: Playback = field(default_factory=Playback)
    votes_to_skip: list[str] = field(default_factory=list) # holds usernames of people who voted to skip the current track
    version: int = 0 # how many times room saved