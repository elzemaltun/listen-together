# DS Listening Rooms

A distributed web application where multiple users listen to music together in shared virtual rooms.
Built as a project for the Distributed Systems course (University of Bologna).

Users create or join rooms with a room code, browse a small catalogue of tracks, manage a shared queue,
vote to skip, and control playback together. Several backend instances run at the same time, and users
connected to different instances still see the same room state in real time.

The focus is on distributed communication, shared-state management, consistency, and fault tolerance,
not on building a full music streaming service.

## Tech stack

| Part | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Real-time communication | WebSockets |
| Request/response API | HTTP REST |
| Storage | MongoDB |
| Deployment | Docker, Docker Compose |

## Repository layout

```
backend/    FastAPI application
frontend/   React application
docs/       Report and design notes
```

## Running the backend

Requires Python 3.12+. From the `backend/` folder:

```
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt

uvicorn app.main:app --reload   # start the server on http://localhost:8000
pytest                          # run the tests
```

Open http://localhost:8000/docs to try the API from the browser.

## Status

Work in progress. Currently implemented: creating, joining and viewing rooms (single backend, in-memory storage).
