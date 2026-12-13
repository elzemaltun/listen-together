from app.models import Track

def get_tracks() -> list[Track]:
    return [
        Track(id="1", title="Song 1", artist="Artist 1", duration=180),
        Track(id="2", title="Song 2", artist="Artist 2", duration=200),
        Track(id="3", title="Song 3", artist="Artist 3", duration=240),
        Track(id="4", title="Song 4", artist="Artist 4", duration=210),
        Track(id="5", title="Song 5", artist="Artist 5", duration=190),
    ]