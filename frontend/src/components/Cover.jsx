import { MusicIcon } from "../icons.jsx";
import { hueFor } from "../utils.js";

// A generated "album cover": a gradient whose colour depends on the track id.
export default function Cover({ trackId, size = 48 }) {
  const hue = hueFor(trackId ?? "none");
  const style = {
    width: size,
    height: size,
    background: trackId
      ? `linear-gradient(135deg, hsl(${hue} 70% 62%), hsl(${(hue + 50) % 360} 65% 38%))`
      : "var(--surface-2)",
  };
  return (
    <div className="cover" style={style}>
      <MusicIcon width={size * 0.42} height={size * 0.42} />
    </div>
  );
}
