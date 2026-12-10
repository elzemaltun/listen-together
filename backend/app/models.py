"""Data shapes used across the application."""

from dataclasses import dataclass, field


@dataclass
class Room:
    code: str
    host: str
    participants: list[str] = field(default_factory=list)
