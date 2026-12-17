import { useState, useEffect } from "react";

import JoinScreen from "./components/JoinScreen.jsx";
import RoomScreen from "./components/RoomScreen.jsx";

export default function App() {
  const [me, setMe] = useState(null);
  const [room, setRoom] = useState(null);
  const [catalogue, setCatalogue] = useState([]); 

  useEffect(() => {
    // Load the catalogue when the page first opens, runs only once
    fetch("/catalogue").then((response) => response.json()).then((tracks) => setCatalogue(tracks));
  }, []);

  async function createRoom(username) {
    const response = await fetch("/rooms", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ username }),
    });
    const newRoom = await response.json();
    setMe(username);
    setRoom(newRoom);
  }

  async function joinRoom(code, username) {
    const response = await fetch(`/rooms/${code}/join`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ username }),
    });
    const joinedRoom = await response.json();
    setMe(username);
    setRoom(joinedRoom);
  }

  async function send(path, body){
    const response = await fetch(`/rooms/${room.code}/${path}`, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: body ? JSON.stringify(body) : undefined,
    });
    if (response.ok){
      // for responses that are not ok, keep the curent room instead of breaking the page
      setRoom(await response.json());
    } else {
      console.error("Failed to send request:", path, response.status, await response.json());
    }
  }

  const actions = {
    addToQueue: (trackId) => send("queue", { track_id: trackId }),
    removeFromQueue: async (trackId) => {
      const response = await fetch(`/rooms/${room.code}/queue/?track_id=${trackId}`, { method: "DELETE" }); 
      if (response.ok) { setRoom(await response.json());}},
    play: () => send("play"),
    pause: () => send("pause"),
    skip: () => send("skip"),
    voteSkip: () => send("vote-skip", { username: me }),
  };

  if (!room) {
    return <JoinScreen onCreate={createRoom} onJoin={joinRoom} />;
  }

  return (
    <RoomScreen
      room={room}
      catalogue={catalogue}
      me={me}
      connected={true}
      position={room.playback.position}
      actions={actions}
    />
  );
}
