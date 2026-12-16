from app.models import Track

def get_tracks() -> list[Track]:
    return [
        Track(id="1", title="Canonic in F Minor", artist="Frédéric Chopin", duration=43, file_path="audio/canon-in-f-minor.mp3"),
        Track(id="2", title="Prelude in F# Minor", artist="Frédéric Chopin", duration=75, file_path="audio/prelude-op28-no16.mp3"),
        Track(id="3", title="Waltz in B-flat Major", artist="Frédéric Chopin", duration=126, file_path="audio/waltz-op34-no3.mp3"),
    ]