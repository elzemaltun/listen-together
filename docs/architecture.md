# Architecture

This note describes the planned architecture of the Listening Rooms application:
what the parts are, how they talk to each other, and in which order they will be built.

## 1. Target architecture

```
 ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
 │  Browser 1   │  │  Browser 2   │  │  Browser 3   │   CLIENTS
 │  React app   │  │  React app   │  │  React app   │   (each user's browser)
 │  + <audio>   │  │  + <audio>   │  │  + <audio>   │
 └──────┬───────┘  └──────┬───────┘  └──────┬───────┘
        │   HTTP (REST) + WebSocket          │
        └─────────────────┼──────────────────┘
                          ▼
            ┌───────────────────────────┐
            │      Load balancer        │   ENTRY POINT
            │         (nginx)           │   one address for everyone,
            │  also serves the MP3s and │   sends each user to a backend
            │  the frontend files       │
            └─────┬──────────────┬──────┘
                  │              │
                  ▼              ▼
        ┌──────────────┐  ┌──────────────┐
        │  Backend A   │  │  Backend B   │     BACKEND INSTANCES
        │  FastAPI     │  │  FastAPI     │     identical copies of
        │  REST + WS   │  │  REST + WS   │     the same Python code
        └──────┬───────┘  └──────┬───────┘
               │   read / write  │
               │   + change      │
               │   notifications │
               ▼                 ▼
        ┌──────────────────────────────┐
        │          MongoDB             │      DATABASE
        │  rooms, participants, queue, │      single source of truth
        │  votes, playback state       │      for room state
        └──────────────────────────────┘

        ┌──────────────────────────────┐
        │  audio/  t1.mp3, t2.mp3 ...  │      AUDIO FILES
        │  catalogue.json (metadata)   │      plain files on disk
        └──────────────────────────────┘
```

## 2. Components

| Component | Responsibility | Technology |
|---|---|---|
| Frontend | User interface: join a room, show the queue, buttons, plays audio locally with the browser's `<audio>` element | React (HTML, CSS, JavaScript) |
| Load balancer | Single entry point; distributes client connections across backend instances; serves static files (frontend, MP3s) | nginx |
| Backend instances | Application logic: rooms, queue, votes, playback state; talks to clients and to the database | Python, FastAPI |
| Database | Stores shared room state so that all backend instances see the same data | MongoDB |
| Audio files | The tracks of the catalogue | MP3 files + a JSON metadata file |

### Song data: metadata vs. audio

Song data is split into two kinds, stored differently, following the same pattern used by large
streaming services:

| Kind | Example | Size | Stored in |
|---|---|---|---|
| Metadata | title, artist, duration, file name | a few hundred bytes | `catalogue.json` (may move to MongoDB in step 4) |
| Audio | the MP3 itself | 3–10 MB per track | `audio/` folder, served as static files by nginx |

Audio files are not stored in the database because:

1. **Databases are designed for small, structured, searchable data.** Large binary blobs cannot be
   queried and make the database heavier and slower. MongoDB also limits a document to 16 MB.
2. **Seeking needs partial downloads.** To start playback at a given offset, the browser requests
   only part of the file (HTTP range requests). Static file servers support this out of the box.
3. **Load separation.** Audio downloads would compete with room-state reads and writes. Keeping them
   apart keeps the database responsive for the shared state, which is what the backends depend on.

Large services follow the same split: metadata in databases, audio in object storage (e.g. Amazon S3)
delivered through a CDN. In this project the folder served by nginx plays the role of object storage.

The database therefore only holds the **room state**, which changes often and must be shared between
backend instances.

## 3. Communication

| From → To | Protocol | Typical port | Used for |
|---|---|---|---|
| Browser → Load balancer | HTTP | 80 | REST requests, downloading MP3s and frontend files |
| Browser → Load balancer | WebSocket | 80 | Real-time room updates in both directions |
| Load balancer → Backend | HTTP / WebSocket (forwarded) | 8000 | Same traffic, passed through |
| Backend → MongoDB | MongoDB wire protocol (via Python driver) | 27017 | Reading and writing room state, change notifications |

- **REST (HTTP)** is request → response. Used for one-off operations: create a room, join a room,
  get the catalogue.
- **WebSocket** is a connection that stays open, so the server can push messages at any time.
  Used for live updates: queue changes, votes, play/pause, people joining and leaving.

## 4. Example flow: a user adds a song

Elzem is connected to Backend A, Marco to Backend B. Marco adds a track to the queue.

```
 Marco's browser          Backend B          MongoDB          Backend A        Elzem's browser
      │                       │                 │                 │                  │
 1    │── WS: "add t2" ──────►│                 │                 │                  │
 2    │                       │── save to queue►│                 │                  │
 3    │                       │◄── "queue changed" ──────────────►│                  │
 4    │◄── WS: new queue ─────│                 │                 │── WS: new queue ►│
```

1. Marco's browser sends the action over its WebSocket to Backend B.
2. Backend B writes the change to MongoDB.
3. MongoDB notifies every backend instance that the room changed (change streams).
   This is the core distributed-systems problem of the project: Backend A must learn about a
   change made through Backend B.
4. Each backend pushes the new state to its own connected clients.

**Playback synchronization** follows the same path. The server stores e.g.
`{track: "t2", started_at: <server time>}`. Each browser downloads the MP3 itself and computes
the current position from `started_at`. The server never streams audio; it only says what to
play and when it started.

## 5. Backend internal structure

Inside each backend instance, the code is split into three layers:

```
 ┌─────────────────────────────────────────┐
 │  API layer        (api/)                │  REST endpoints and WebSocket handlers.
 │                                         │  Translates HTTP/WS messages into calls
 │                                         │  to the service layer. No logic here.
 ├─────────────────────────────────────────┤
 │  Service layer    (services/)           │  The rules of the application:
 │                                         │  "a vote passes when more than half vote",
 │                                         │  "only participants can add songs", ...
 ├─────────────────────────────────────────┤
 │  Storage layer    (storage/)            │  Saves and loads rooms. First an in-memory
 │                                         │  dictionary, later MongoDB, behind the
 │                                         │  same interface.
 └─────────────────────────────────────────┘
```

Each layer only calls the one below it. This lets the storage be swapped from memory to MongoDB
without touching the rules, and lets the rules be unit-tested without a server or database.

## 6. Incremental plan

The system is built one box at a time. Each step must run before the next one starts.

```
Step 1:  Browser ── Backend                              REST, rooms in memory
Step 2:  Browser ══ Backend                              + WebSocket live updates
Step 3:  React   ══ Backend                              + real frontend, MP3 playback
Step 4:  React   ══ Backend ── MongoDB                   + database, Docker Compose
Step 5:  React   ══ nginx ══ Backend A/B ── MongoDB      + multiple backend instances
Step 6:  fault-tolerance and consistency experiments     (kill instances, concurrent edits)
```

(`──` = HTTP only, `══` = HTTP + WebSocket)
