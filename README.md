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

Requires Python 3.12+. Run all commands from the `backend/` folder.

### First time only

Create a virtual environment and install the libraries:

```
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS / Linux, activate with `source .venv/bin/activate` instead.

### Every time

1. Open a terminal in the project folder, then activate the environment and start the server:

   ```
   cd backend
   .venv\Scripts\activate
   uvicorn app.main:app --reload
   ```

2. Wait for the line `Application startup complete.` and leave the terminal open.
3. Open http://localhost:8000/docs in the browser to try the API.
4. Press `Ctrl+C` in the terminal to stop the server.

With `--reload`, the server restarts by itself whenever a Python file is saved. Rooms are kept in memory,
so every restart deletes them.

### Running the tests

With the environment activated:

```
python -m pytest
```

## Status

Work in progress. Currently implemented: creating, joining and viewing rooms (single backend, in-memory storage).
