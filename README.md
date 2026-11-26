# Tapo Local Alert Bot (Sound + Console Alert)

Monitors motion/alarm events from your Tapo camera; when a new event is
detected, it plays a short beep sequence on your computer and prints a large,
clearly visible warning in the terminal. **No internet or WhatsApp required**
— it works entirely over your local network.

Your computer must be on and the script must be running for alerts to work.
If the computer is off or the script is stopped, you will not receive alerts.

## 1. Prepare your credentials

**The C425 and other battery-powered Tapo cameras do not support the
"Camera Account" feature** (that feature only exists on adapter-powered
models). Because of this, in `config.yaml`:

- Leave `username` as `"admin"`.
- Put **the password you use to log into the Tapo app** (your TP-Link/Tapo
  account password, the one tied to your email) in the `password` field.

To find your camera's local IP address: open the Tapo app > go to your
camera > **Device Settings > Device Info**.

> If you happen to have another, adapter-powered Tapo camera, those models
> do have a real **Advanced Settings > Camera Account** menu where you can
> create a separate username/password. In that case just put those
> credentials in the `username`/`password` fields instead.

## 2. Setup

```bash
cd tapo-whatsapp-alert
python -m venv .venv
.venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Fill in the settings

Open `config.yaml` and replace the placeholders with your own values:

- `camera.host` → the camera's local IP (4 parts, e.g. `192.168.1.104`)
- `camera.password` → your Tapo account password

## 4. Run it

```bash
python alert.py
```

On success you'll see "Connection successful, monitoring ..." in the
terminal. When the camera detects motion, within a few seconds your computer
will beep and a large ALARM banner will appear in the terminal.

## Settings tips

- **`poll_interval_seconds`**: on battery-powered cameras like the C425,
  polling too often drains the battery faster and can cause the camera to
  return errors (rate limiting). 20–30 seconds is a safe range.
- **`cooldown_seconds`**: minimum wait time between consecutive alerts, so
  you don't get dozens of alerts in a row while something moves around in
  the yard.
- The script catches connection drops (e.g. red light/Wi-Fi issues) and
  automatically retries after a few seconds; you shouldn't need to
  intervene manually.
- If you don't hear the sound, check your computer's volume —
  `winsound.Beep` uses the system volume.

## Approximate live view: live_view.py

Since the C425 doesn't support a real continuous RTSP video stream, we can't
offer a true "live" feed. Instead, `live_view.py` repeatedly pulls a snapshot
from the camera and auto-refreshes it in your browser every few seconds —
not a smooth real-time video, but close enough in practice for keeping an
eye on a yard or door.

To run it (uses the same `config.yaml`, no extra setup needed):

```powershell
python live_view.py
```

Once you see "Open this in your browser: http://127.0.0.1:8080" in the
terminal, open that address in your browser. You can run this at the same
time as `alert.py` (each connects to the camera separately), so you can
watch the feed while still getting alarm sounds.

## Later, if you want

If your computer isn't always on and you want remote (away-from-home)
notifications, this setup could later be extended with an internet-based
notification method such as a Telegram bot or email.

---

## ⚠️ Disclaimer

This is a personal/hobby project, still a work in progress. Some known
issues and edge cases (connection handling, error reporting, camera
quirks, etc.) have **not** been fully fixed yet in this version. It is
provided "as is", without any warranty of reliability, security, or
fitness for a particular purpose — including for something as important
as home security monitoring. **By using this script, you accept full
responsibility for any consequences of its use** (missed alerts, false
alerts, exposed credentials, downtime, or anything else). Use at your own
risk, and don't rely on it as your only means of security monitoring.
