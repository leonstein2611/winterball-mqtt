import os
import json
import spotipy
from spotipy.oauth2 import SpotifyOAuth

# ==== Spotify Setup ====
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
    raise RuntimeError(
        "Spotify credentials are missing. "
        "Set SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET as environment variables."
    )

sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=SPOTIFY_CLIENT_ID,
    client_secret=SPOTIFY_CLIENT_SECRET,
    redirect_uri="http://127.0.0.1:8888/callback",
    scope="playlist-read-private"
))

def extract_playlist_tracks(playlist_id):
    results = sp.playlist_items(playlist_id)
    tracks = results["items"]

    # Playlist kann mehrere Pages haben → komplett laden
    while results["next"]:
        results = sp.next(results)
        tracks.extend(results["items"])

    return tracks


def create_json_from_playlist(playlist_id, output_file="songs.json"):
    tracks = extract_playlist_tracks(playlist_id)

    mapping = {}

    for item in tracks:
        track = item["track"]
        if not track:
            continue

        track_name = track["name"]
        artist = track["artists"][0]["name"]

        # Key: "Song - Artist"
        key = f"{track_name}"

        mapping[key] = None  # Folie später eintragen

    # JSON speichern
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(mapping, f, indent=4, ensure_ascii=False)

    print(f"\n✓ songs.json wurde erfolgreich erstellt!")
    print(f"→ {len(mapping)} Titel exportiert\n")


if __name__ == "__main__":
    print("Bitte gib die Spotify-Playlist-ID ein.")
    print("(Tipp: Rechtsklick auf Playlist → Teilen → Link kopieren.)") 
    
    playlist_url = input("\nPlaylist-Link oder ID: ").strip()

    # Playlist-ID extrahieren
    if "playlist/" in playlist_url:
        playlist_id = playlist_url.split("playlist/")[1].split("?")[0]
    else:
        playlist_id = playlist_url

    create_json_from_playlist(playlist_id)
