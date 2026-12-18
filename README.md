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

## Backend structure

```
                           BROWSER (each tab)
              │ HTTP requests                ║ WebSocket (opened by the browser)
              ▼                              ▼
   ┌──────────────────────────┐   ┌────────────────────────────┐
   │ api/rooms.py             │   │ api/ws.py                  │   PRESENTATION
   │ api/catalogue.py         │   │ (accepts WebSocket         │   (entry points)
   │ (actions)                │   │  connections)              │
   └─────┬───────────┬────────┘   └─────────────┬──────────────┘
         │           │ broadcast                │ connect / disconnect
         │           ▼                          ▼
         │     ┌─────────────────────────────────────────┐
         │     │ realtime/ConnectionManager              │──► pushes the new room
         │     │ (remembers open tabs, per room)         │    to every open tab
         │     └─────────────────────────────────────────┘
         ▼
   ┌──────────────────────────┐
   │ services/rooms.py        │   BUSINESS LOGIC
   └─────┬────────────────────┘
         ▼
   ┌──────────────────────────┐
   │ storage/memory.py        │   DATA ACCESS
   │ storage/catalogue.py     │
   └──────────────────────────┘

main.py: creates RoomService + ConnectionManager, keeps them in app.state,
         and plugs in the routers.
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

### Connecting from another computer

Both computers must be on the same network (e.g. the same Wi-Fi).

1. Start the server with `uvicorn app.main:app --reload --host 0.0.0.0` so it accepts outside connections.
2. Find this computer's IP with `ipconfig` (look for **IPv4 Address**, e.g. `192.168.1.23`).
3. On the other computer, open `http://<that IP>:8000/docs`.
4. If Windows asks, allow Python through the firewall on **private networks** only.

### Running the tests

With the environment activated:

```
python -m pytest
```

### Watching live updates in the browser

Until the frontend exists, the browser console can act as a client that listens to a room.

1. Create a room in http://localhost:8000/docs and copy its code.
2. In another tab, open http://localhost:8000/, press `F12` and go to **Console**.
3. Paste this, replacing `ABC123` with the room code (if Chrome blocks pasting, type `allow pasting` first):

   ```js
   ws = new WebSocket("ws://localhost:8000/rooms/ABC123/ws");
   ws.onmessage = (e) => console.log(JSON.parse(e.data));
   ```

4. The console prints the current room immediately.
5. Change the room from `/docs` (join, add to queue, play, pause, skip). A new message appears in the console without reloading.

Saving a Python file restarts the server (`--reload`), which deletes all rooms and closes the connection.

## Running the frontend

Requires Node.js 20+. Run all commands from the `frontend/` folder.

```
npm install        # first time only
npm run dev        # start the page on http://localhost:5173
npm test           # run the frontend tests (Vitest)
```

The page forwards `/rooms`, `/catalogue` and `/audio` to the backend on port 8000 (see `vite.config.js`), so start the backend too.

All buttons call the real backend, and other tabs update live through the WebSocket. Each tab remembers its room in `sessionStorage`, so a refresh keeps you in the room. Audio plays in every tab, starting at the room's current second.

## Debugging a request

When a button does nothing, find which layer is wrong:

1. **See what the page sends:** `F12` → **Network** → click the failed (red) request. Check the URL, method, **Payload** and **Response**.
2. **Compare with `/docs`:** if the page's request differs from the correct one, the bug is in the frontend code.
3. **Send the correct request with curl to port 8000:** if it fails, the bug is in the backend.
4. **Send it to port 5173:** if it works on 8000 but fails here, the bug is in the forwarding (`vite.config.js`).

The status code says where to look: `404` = wrong URL, `422` = wrong body (the `detail` names the field), `500` = the backend crashed.

Use curl from a **Git Bash** terminal (PowerShell's `curl` is a different command and breaks JSON quotes):

```bash
curl -i -X POST http://localhost:8000/rooms -H "Content-Type: application/json" -d '{"username":"elzem"}'
curl -i http://localhost:8000/rooms/ABC123
```

`-X` = method, `-H` = header, `-d` = body, `-i` = also show the status.

## Status

Work in progress. Single backend with in-memory storage. Currently implemented:

- Creating, joining and viewing rooms
- Catalogue of tracks
- Shared queue: add and remove tracks
- Playback: play, pause and skip, with position tracking
- Live updates: every room change is pushed to connected tabs over WebSocket

## Known issues

- **Removing a duplicated song:** `remove_from_queue` removes the first copy of a track, not necessarily the one the user chose. Fix: remove by queue position instead of track id.
- **Song end is not detected:** nothing moves the room to the next track when a song finishes. Plan: browsers report "track ended" and the server ignores duplicate reports.
- **Rooms are lost on restart:** rooms live in memory until MongoDB is added.
- **Concurrent edits:** with several backend instances, two simultaneous changes to the same room can overwrite each other (lost update). To be handled in the multi-instance step.
- **No "leave room":** users stay in `participants` after closing the tab, so they cannot rejoin with the same name (409) and still count in the skip vote majority.
- **Sound may be blocked after a refresh:** Firefox and Safari refuse `play()` until the user clicks on the page (`NotAllowedError`); Chrome and Opera did not block it in our tests. Planned fix: a "Tap to listen" banner (styles already in `styles.css`).

## Design decisions

- **Jukebox model:** a song leaves the queue when it starts playing, so there is no "previous". Possible extension: a `history` list.
- **Duplicates allowed:** the same track can be in the queue more than once.
- **Queue stores track ids only:** titles and durations come from the catalogue.
- **Fixed catalogue:** tracks are a Python list in `storage/catalogue.py`.
- **Server owns playback state:** clients send actions (play, pause, skip), never positions, so there is one source of truth.
- **No authentication:** anyone with the room code can change the room.
- **Layered backend:** api / services / storage; clean or hexagonal architecture was considered too heavy for this size.
