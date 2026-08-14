import os
import tkinter as tk
from tkinter import ttk
import win32com.client
import paho.mqtt.client as mqtt
import queue
import threading

# =======================
# PowerPoint Setup
# =======================
ppt = win32com.client.Dispatch("PowerPoint.Application")
ppt.Visible = True

# Präsentation öffnen, falls keine aktiv ist
PRESENTATION_PATH = os.getenv(
    "POWERPOINT_PATH",
    r"C:\path\to\presentation.pptx"
)
if ppt.Presentations.Count == 0:
    presentation = ppt.Presentations.Open(PRESENTATION_PATH)
else:
    presentation = ppt.ActivePresentation

# Diashow starten
if ppt.SlideShowWindows.Count == 0:
    presentation.SlideShowSettings.Run()
slideshow = ppt.SlideShowWindows(1).View

def goto_slide_safe(slide_num):
    if ppt.SlideShowWindows.Count > 0:
        total_slides = ppt.ActivePresentation.Slides.Count
        # Sicherstellen, dass die Folie existiert
        slide_num = max(1, min(slide_num, total_slides))
        ppt.SlideShowWindows(1).View.GotoSlide(slide_num)

# =======================
# Thread-safe Queue für Folienbefehle
# =======================
slide_queue = queue.Queue()

# =======================
# GUI Setup
# =======================
root = tk.Tk()
root.title("Winterball Empfänger")
root.geometry("450x350")

ttk.Label(root, text="Empfangene Folienbefehle:", font=("Arial", 12)).pack(pady=5)

log_box = tk.Text(root, height=15, width=55)
log_box.pack(padx=10, pady=5)

def gui_log(text):
    slide_queue.put(("log", text))  # über Queue thread-safe an GUI senden

# =======================
# MQTT Setup
# =======================

BROKER_IP = os.getenv("MQTT_BROKER_IP", "127.0.0.1")
TOPIC = "winterball/folie"

def on_connect(client, userdata, connect_flags, reason_code, properties):
    if reason_code == 0:
        gui_log("✅ Mit MQTT-Broker verbunden")
        client.subscribe(TOPIC)
        gui_log(f"📡 Topic abonniert: {TOPIC}")
    else:
        gui_log(f"❌ MQTT-Verbindung fehlgeschlagen: {reason_code}")

def on_message(client, userdata, msg):
    try:
        slide_num = int(msg.payload.decode())
        slide_queue.put(slide_num)
        gui_log(f"Empfangen: Folie {slide_num}")
    except Exception as e:
        gui_log(f"Fehler beim Verarbeiten: {e}")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER_IP, 1883, 60)

threading.Thread(
    target=client.loop_forever,
    daemon=True
).start()

# =======================
# Queue-Check für GUI & Folienwechsel
# =======================
def check_queue():
    while not slide_queue.empty():
        item = slide_queue.get()
        if isinstance(item, tuple) and item[0] == "log":
            log_box.insert(tk.END, item[1] + "\n")
            log_box.see(tk.END)
        else:
            # Folienwechsel
            goto_slide_safe(item)
    root.after(100, check_queue)

root.after(100, check_queue)
root.mainloop()


