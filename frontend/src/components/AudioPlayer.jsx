import { useEffect, useRef } from "react";

// Plays the room's current song in this tab. It has no buttons: the room state decides.
export default function AudioPlayer({ track, playback }){
    const audioRef = useRef(null);
    const src = track ? `/${track.file_path}` : null;     // e.g. "/audio/waltz-op34-no3.mp3"
    
    useEffect(() => {
        const audio = audioRef.current;
        if (src && playback.is_playing){
            audio.play()
        } else {
            audio.pause()
        }
    }, [src, playback.is_playing]);
    
    return <audio ref={audioRef} src={src}/>;
}