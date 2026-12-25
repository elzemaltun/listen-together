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
backend/             FastAPI application (+ Dockerfile)
frontend/            React application (+ Dockerfile, nginx.conf)
docs/                Report and design notes
docker-compose.yml   Starts MongoDB, backend and frontend together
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

### How a click reaches every tab (several backends)

| Part | Its job | Faces |
|---|---|---|
| Endpoints (`api/rooms.py`) | receive clicks and save the room to MongoDB | tabs → backend |
| Listener (`realtime/changes.py`) | hears "a room changed!" from MongoDB | MongoDB → backend |
| Manager (`realtime/connections.py`) | holds the open WebSockets and pushes the room to its own tabs | backend → tabs |

```
                 ① save
Tab A ──HTTP──> Backend 1 ─────────> MongoDB
                                        │ ② "room ABC123 changed!" (to EVERY listener)
                    ┌───────────────────┴───────────────────┐
                    ▼                                       ▼
          Backend 1: listener                      Backend 2: listener
                    │ ③                                     │ ③
          Backend 1: manager ──WS──> Tab A        Backend 2: manager ──WS──> Tab B
```

① The endpoint saves the room. ② MongoDB tells every backend's listener. ③ Each listener hands the room to its own manager, which pushes it to its tabs. Backends never talk to each other directly.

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

The MongoDB tests (`test_mongo_store.py`) run only when MongoDB is up (`docker compose up -d mongo`); otherwise they are skipped.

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

## Running everything with Docker

Requires Docker Desktop (running). Use two terminals, both in the repository root.

**Terminal 1: start everything and watch the logs** (this terminal stays busy):

```
docker compose up --build      # build the images and start mongo, backend, frontend
docker compose up --build --scale backend=2 --no-attach mongo   # two backends, without MongoDB's log lines
```

Open http://localhost:8080 (API docs: http://localhost:8080/docs). `Ctrl+C` here stops everything.

**Terminal 2: everything else, while terminal 1 is running:**

| Command | What it does |
|---|---|
| `docker compose ps` | List the containers and their status (mongo should be `healthy`) |
| `docker compose logs backend` | Show the backend's log: the requests that reached it |
| `docker compose exec mongo mongosh listen_together --eval "db.rooms.find()"` | Show the rooms stored in MongoDB |
| `docker compose restart backend` | Restart only the backend. Rooms stay; tabs reconnect by themselves |
| `docker compose down` | Stop and remove the containers. Rooms stay (they are in a Docker volume) |
| `docker compose down -v` | Same, and also delete the MongoDB data (clean start) |
| `docker compose up -d mongo` | Start only MongoDB, in the background (for dev mode or the Mongo tests) |
| `docker stop listen-together-backend-2` | Stop one backend, to simulate a crash (names: `docker compose ps`) |
| `docker start listen-together-backend-2` | Start it again |

After `docker compose down`, start again in terminal 1 with `docker compose up`.

- **After changing code, keep `--build`:** an image is a snapshot of the code at build time. Without `--build`, Docker reuses the old image and your changes do not appear.
- **Only Docker is needed** to run the app this way; `.venv` and `npm install` are only for development mode.
- **nginx** (in the frontend container) serves the page and forwards `/rooms`, `/catalogue`, `/audio` to the backends, like the Vite proxy in development. It takes turns between backends and asks Docker's DNS again every 5 s, so a stopped backend is skipped and a restarted one is used again.
- **MongoDB only, for local development:** `docker compose up -d mongo`, then start uvicorn with `MONGO_URL` set (PowerShell: `$env:MONGO_URL="mongodb://localhost:27017/?directConnection=true"`). Without `MONGO_URL` the backend keeps rooms in memory.
- **`directConnection=true`:** MongoDB runs as a one-member replica set (needed for change streams); this option tells the driver to talk to that one server directly.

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

Work in progress. One or more backends; rooms in MongoDB (Docker) or in memory. Currently implemented:

- Creating, joining and viewing rooms
- Catalogue of tracks
- Shared queue: add and remove tracks
- Playback: play, pause and skip, with position tracking
- Skip voting (majority) and automatic next track when a song ends (duplicate reports ignored)
- Live updates: every room change is pushed to connected tabs over WebSocket
- Synchronized audio in every tab, with a live progress bar
- MongoDB storage and Docker Compose setup
- Several backends (`--scale backend=2`): every change reaches every tab, whichever backend it is connected to
- Automatic reconnect: if a tab's backend stops, the tab reconnects through nginx to a running one and gets the current room
- No lost updates: each room has a version; a save based on an outdated copy is rejected and the action is retried on the fresh room

## Known issues

- **Removing a duplicated song:** `remove_from_queue` removes the first copy of a track, not necessarily the one the user chose. Fix: remove by queue position instead of track id.
- **Rooms are lost on restart (in-memory mode only):** without `MONGO_URL` rooms live in memory. With MongoDB they are kept.
- **Database calls block briefly:** the service uses the synchronous PyMongo driver inside async endpoints, so each MongoDB call pauses the server for about a millisecond. Fine at this scale; fix: the async driver.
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
- **Optimistic concurrency (version number) instead of locks:** conflicts are rare, so backends never wait for each other; a rejected save is retried (up to 5 times).
- **MongoDB as the message bus:** backends never talk to each other; each one listens to MongoDB change streams and pushes changes to its own tabs, so backends stay stateless.
