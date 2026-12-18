// Small inline SVG icons, so the app needs no icon library.

const filled = { width: 20, height: 20, viewBox: "0 0 24 24", fill: "currentColor", "aria-hidden": true };
const outlined = {
  width: 18, height: 18, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor",
  strokeWidth: 2, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": true,
};

export const PlayIcon = (props) => (
  <svg {...filled} {...props}><path d="M8 5.6v12.8a1 1 0 0 0 1.53.85l10.2-6.4a1 1 0 0 0 0-1.7L9.53 4.75A1 1 0 0 0 8 5.6z" /></svg>
);

export const PauseIcon = (props) => (
  <svg {...filled} {...props}><rect x="6" y="5" width="4" height="14" rx="1.2" /><rect x="14" y="5" width="4" height="14" rx="1.2" /></svg>
);

export const SkipIcon = (props) => (
  <svg {...filled} {...props}><path d="M5 6.1v11.8a1 1 0 0 0 1.58.81L14.5 13v5a1 1 0 0 0 2 0V6a1 1 0 0 0-2 0v5L6.58 5.29A1 1 0 0 0 5 6.1z" /></svg>
);

export const VoteIcon = (props) => (
  <svg {...outlined} {...props}><path d="M5 6l6 6-6 6" /><path d="M12 6l6 6-6 6" /></svg>
);

export const PlusIcon = (props) => (
  <svg {...outlined} {...props}><path d="M12 5v14M5 12h14" /></svg>
);

export const CloseIcon = (props) => (
  <svg {...outlined} {...props}><path d="M6 6l12 12M18 6L6 18" /></svg>
);

export const CopyIcon = (props) => (
  <svg {...outlined} {...props}><rect x="9" y="9" width="11" height="11" rx="2" /><path d="M5 15V6a2 2 0 0 1 2-2h9" /></svg>
);

export const CheckIcon = (props) => (
  <svg {...outlined} {...props}><path d="M5 12.5l4.5 4.5L19 7.5" /></svg>
);

export const MusicIcon = (props) => (
  <svg {...outlined} {...props}><path d="M9 18V5l11-2v13" /><circle cx="6" cy="18" r="3" /><circle cx="17" cy="16" r="3" /></svg>
);

export const SpeakerIcon = (props) => (
  <svg {...outlined} {...props}><path d="M11 5 6 9H3v6h3l5 4V5z" /><path d="M15.5 8.5a5 5 0 0 1 0 7" /><path d="M18.5 5.5a9 9 0 0 1 0 13" /></svg>
);
