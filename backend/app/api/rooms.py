"""API layer: turns HTTP requests into calls to the room service.

Each function is one REST endpoint. Its job is only to read the request,
call the service, and translate the result (or error) into an HTTP response.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.models import Room, Playback
from app.services.rooms import RoomNotFound, RoomService, UsernameTaken, TrackNotFound, NoTracksInQueue

router = APIRouter(prefix="/rooms", tags=["rooms"])


# --- Request and response shapes (FastAPI validates and documents these) ---

class UsernameRequest(BaseModel):
    username: str = Field(min_length=1, max_length=30)


class TrackRequest(BaseModel):
    track_id: str


class RoomResponse(BaseModel):
    code: str
    host: str
    participants: list[str]
    queue: list[str]
    playback: Playback

    @classmethod
    def from_room(cls, room: Room) -> "RoomResponse":
        return cls(code=room.code, host=room.host, participants=room.participants, queue=room.queue, playback=room.playback)


# --- Dependency: gives each endpoint the shared RoomService ---

def get_room_service(request: Request) -> RoomService:
    return request.app.state.room_service


# --- Endpoints ---

@router.post("", status_code=status.HTTP_201_CREATED)
def create_room(
    body: UsernameRequest, service: RoomService = Depends(get_room_service)
) -> RoomResponse:
    room = service.create_room(body.username)
    return RoomResponse.from_room(room)


@router.post("/{code}/join")
def join_room(
    code: str, body: UsernameRequest, service: RoomService = Depends(get_room_service)
) -> RoomResponse:
    try:
        room = service.join_room(code, body.username)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except UsernameTaken:
        raise HTTPException(status.HTTP_409_CONFLICT, "Username already in this room")
    return RoomResponse.from_room(room)


@router.get("/{code}")
def get_room(code: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.get_room(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    return RoomResponse.from_room(room)

@router.post("/{code}/queue")
def add_to_queue(code: str, track_id: TrackRequest , service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.add_to_queue(code, track_id.track_id)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except TrackNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    return RoomResponse.from_room(room)

@router.post("/{code}/play")
def play(code: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.play(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except NoTracksInQueue:
        raise HTTPException(status.HTTP_409_CONFLICT, "No tracks in queue")
    return RoomResponse.from_room(room)

@router.post("/{code}/pause")
def pause(code: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.pause(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    return RoomResponse.from_room(room)

@router.post("/{code}/skip")
def skip(code: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.skip(code)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    return RoomResponse.from_room(room)

@router.delete("/{code}/queue/")
def remove_from_queue(code: str, track_id: str, service: RoomService = Depends(get_room_service)) -> RoomResponse:
    try:
        room = service.remove_from_queue(code, track_id)
    except RoomNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Room not found")
    except TrackNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Track not found")
    return RoomResponse.from_room(room)