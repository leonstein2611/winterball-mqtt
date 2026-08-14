# Winterball MQTT

A distributed music-to-PowerPoint synchronization tool built for a school winter ball.

The system monitors the currently playing Spotify track on one computer, maps known songs to PowerPoint slide numbers and sends slide commands over **MQTT** to a second computer. The receiver then controls a running PowerPoint presentation through Windows COM automation.

This separates the music computer from the presentation computer while keeping both systems synchronized over the local network.

## System Architecture

```text
┌──────────────────────┐
│      Sender PC       │
│                      │
│ Spotify playback     │
│       ↓              │
│ sender.py            │
│       ↓              │
│ songs.json mapping   │
└─────────┬────────────┘
          │
          │ MQTT
          │ topic: winterball/folie
          ▼
┌──────────────────────┐
│  Mosquitto Broker    │
│  Local IPv4 network  │
└─────────┬────────────┘
          │
          │ MQTT
          ▼
┌──────────────────────┐
│     Receiver PC      │
│                      │
│ receiver_mqtt.py     │
│       ↓              │
│ PowerPoint COM       │
│       ↓              │
│ Slide presentation   │
└──────────────────────┘
```

## Sender

The sender reads the current Spotify playback state and checks whether the song exists in the local `songs.json` mapping.

If a match is found, the assigned slide number is sent to the MQTT broker.

<p align="center">
  <img src="docs/screenshots/sender_mapped.png" alt="Sender with mapped Spotify track" width="680">
</p>

Songs without an assigned slide are detected but do not trigger a PowerPoint command.

<p align="center">
  <img src="docs/screenshots/sender_unmapped.png" alt="Sender showing song without slide mapping" width="680">
</p>

## Receiver

The receiver subscribes to the MQTT topic:

```text
winterball/folie
```

After connecting successfully, it waits for slide commands from the sender.

<p align="center">
  <img src="docs/screenshots/receiver_connected.png" alt="Receiver connected to MQTT broker" width="520">
</p>

Incoming commands are shown in the receiver window and forwarded to PowerPoint.

<p align="center">
  <img src="docs/screenshots/receiver_commands.png" alt="Receiver showing received slide commands" width="520">
</p>

## Mosquitto MQTT Broker

The sender and receiver communicate through a local **Mosquitto MQTT broker**.

The broker computer must be reachable from both devices over the same local network. For this project, the applications are configured using the broker computer's **IPv4 address**, for example:

```text
192.168.0.100
```

Do not use the example address blindly. Replace it with the actual IPv4 address of the computer running Mosquitto.

### Finding the IPv4 Address

On the broker computer:

```powershell
ipconfig
```

Look for the active network adapter and its `IPv4 Address`.

## Starting and Stopping Mosquitto

On Windows, Mosquitto can run as a Windows service.

Open **PowerShell or Command Prompt as Administrator**.

Start the broker:

```powershell
Start-Service mosquitto
```

or:

```cmd
net start mosquitto
```

Stop the broker:

```powershell
Stop-Service mosquitto
```

or:

```cmd
net stop mosquitto
```

<p align="center">
  <img src="docs/screenshots/mosquitto_service.png" alt="Mosquitto Windows service commands" width="900">
</p>

For occasional use, the Mosquitto service can be configured with a manual startup type so that it does not run permanently in the background:

```powershell
Set-Service mosquitto -StartupType Manual
```

## Configuration

Local configuration values are supplied through environment variables and are intentionally not stored directly in the source code.

A public example is provided in:

```text
.env.example
```

Example:

```env
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret

# IPv4 address of the computer running Mosquitto
MQTT_BROKER_IP=192.168.0.100

# Presentation file on the receiver computer
POWERPOINT_PATH=C:\path\to\presentation.pptx
```

### Temporary PowerShell Configuration

Environment variables can be set for the current PowerShell session:

```powershell
$env:SPOTIFY_CLIENT_ID="your_client_id"
$env:SPOTIFY_CLIENT_SECRET="your_client_secret"
$env:MQTT_BROKER_IP="192.168.0.100"
```

On the receiver computer, also set:

```powershell
$env:POWERPOINT_PATH="C:\path\to\presentation.pptx"
```

These values only exist in the current PowerShell session.

## Song Mapping

The local file:

```text
songs.json
```

maps Spotify track names to PowerPoint slide numbers.

Example:

```json
{
  "Example Song A": 1,
  "Example Song B": 2,
  "Example Song C": 3,
  "Example Song D": 4
}
```

The real `songs.json` file is intentionally excluded from version control. A public example is provided as:

```text
songs.example.json
```

## Playlist Import Helper

`playlist_to_json.py` can be used to retrieve Spotify playlist tracks and prepare the song mapping used by the sender.

Spotify credentials are provided through environment variables rather than hard-coded in the script.

## Project Structure

```text
winterball-mqtt/
├── docs/
│   └── screenshots/
├── .env.example
├── .gitignore
├── playlist_to_json.py
├── receiver_mqtt.py
├── sender.py
├── songs.example.json
└── README.md
```

Local files such as `songs.json`, `.env`, Spotify caches and generated executables are intentionally excluded from Git.

## Requirements

The project is designed for Windows because the receiver uses PowerPoint COM automation.

Main requirements include:

- Python 3
- Mosquitto MQTT broker
- Microsoft PowerPoint
- Spotify Developer application
- Spotify account with playback available
- sender and receiver computers on the same local network

Typical Python dependencies include:

```text
paho-mqtt
spotipy
pywin32
```

## Running the System

A typical startup sequence is:

### 1. Start Mosquitto

On the broker computer, in an Administrator terminal:

```powershell
Start-Service mosquitto
```

### 2. Configure the Receiver

```powershell
$env:MQTT_BROKER_IP="192.168.0.100"
$env:POWERPOINT_PATH="C:\path\to\presentation.pptx"

python receiver_mqtt.py
```

### 3. Configure the Sender

```powershell
$env:SPOTIFY_CLIENT_ID="your_client_id"
$env:SPOTIFY_CLIENT_SECRET="your_client_secret"
$env:MQTT_BROKER_IP="192.168.0.100"

python sender.py
```

### 4. Play a Mapped Spotify Track

When the sender detects a known song, it publishes the mapped slide number.

### 5. Receiver Changes the PowerPoint Slide

The receiver receives the command through MQTT and controls PowerPoint on the presentation computer.

## Privacy and Repository Safety

The public repository intentionally excludes:

- Spotify Client ID and Client Secret
- real `.env` configuration
- local `songs.json`
- Spotify cache files
- generated executables and build output
- computer-specific presentation paths
- hard-coded local network addresses

Only example configuration and example song mappings are committed.

## Background

This project was created to support a school winter ball where music playback and the PowerPoint presentation were handled on separate computers.

MQTT provided a lightweight way to send slide commands across the local network without requiring the presentation computer to run the Spotify integration itself.

## License

This project is licensed under the MIT License. See [LICENSE.md](LICENSE.md) for details.

## Author

**Leon Stein**

Technical projects in software, embedded systems, robotics and automation.
