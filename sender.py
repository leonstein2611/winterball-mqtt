import os
import time
import json
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import paho.mqtt.client as mqtt
import tkinter as tk
from tkinter import ttk

# === SONG MAP ===
with open("songs.json", "r", encoding="utf-8") as f:
    SONG_MAP = json.load(f)

# === MQTT Setup ===
BROKER_IP = os.getenv("MQTT_BROKER_IP", "127.0.0.1")
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect(BROKER_IP, 1883, 60)
mqtt_client.loop_start()

# === SPOTIFY ===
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
    scope="user-read-playback-state"
))

# === GUI ===
root = tk.Tk()
root.title("Winterball Musik-Steuerung (Sender)")
root.geometry("700x500")

song_name_var = tk.StringVar()
status_var = tk.StringVar()

ttk.Label(root, text="Aktueller Song:").pack(pady=5)
ttk.Label(root, textvariable=song_name_var, font=("Arial", 14)).pack()

ttk.Label(root, text="Status:").pack(pady=10)
ttk.Label(root, textvariable=status_var, font=("Arial", 12)).pack()

def tracker():
    try:
        playback = sp.current_playback()

        if playback and playback["item"]:
            track_name = playback["item"]["name"]
            song_name_var.set(track_name)

            if track_name in SONG_MAP:
                slide_num = SONG_MAP[track_name]
                mqtt_client.publish("winterball/folie", slide_num)
                status_var.set(f"➡ Folie {slide_num} gesendet")
            else:
                status_var.set("Song ohne Folienzuordnung")
    except Exception as e:
        status_var.set(f"Fehler: {e}")

    root.after(1000, tracker)

tracker()
root.mainloop()
