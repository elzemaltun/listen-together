import { useEffect, useRef } from "react";
import { currentPosition } from "../utils.js";

// Plays the room's current song in this tab. It has no buttons: the room state decides.
export default function AudioPlayer({ track, playback, onEnded }){
    const audioRef = useRef(null);
    const src = track ? `/${track.file_path}` : null;     // e.g. "/audio/waltz-op34-no3.mp3"
    
    useEffect(() => {
        const audio = audioRef.current;
        if (src && playback.is_playing){
            audio.currentTime = currentPosition(playback);
            audio.play()
        } else {
            audio.pause()
        }
    }, [src, playback.is_playing, playback.updated_at]);
    
    return <audio ref={audioRef} src={src} onEnded={onEnded}/>;
}