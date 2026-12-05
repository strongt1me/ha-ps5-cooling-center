# PS5 Cooling and System Center – Home Assistant Integration

**English** | [Deutsch](README.de.md)

A standalone Home Assistant **custom integration** that reads live sensor
data from [PS5 Cooling and System Center - Pro](https://github.com/strongt1me/ps5-cooling-system-center-pro)
(a jailbroken-PS5 payload app) over its existing local HTTP API, and exposes
it as Home Assistant entities.

This is its own, independent project. It does **not** modify or depend on
the PS5 app's source tree — it only talks to the JSON API the app already
serves on the console (`GET /api/v1/status`, default port `8086`).

## What you get

- **Console state** (on / rest mode / off): read straight from the console
  over its discovery protocol (UDP 9302), so it works even while the app is
  not running and while the console is in rest mode. Attributes: console
  name, ID, system version, running title ID.
- **Buttons**: rest mode, power off and restart, sent through the app's own
  power API (`POST /api/v1/power`). No Remote Play needed. They are only
  available while the app answers.
- **Sensors**: CPU/SoC/GPU temperature, hottest temperature, CPU load,
  fan speed (measured + target), SoC power, CPU frequency, cooling
  profile, currently running game title/state, average and target
  temperature.
- **More sensors**: frame rate, GPU clock, power (GPU, total), last boot,
  free space (internal, M.2, usb0), running payloads (with their names),
  and as diagnostics IP address, Wi-Fi signal, firmware and app version.
  The device page shows the console model and firmware.
- **Start a game**: choose it in *Game to start*, then press *Start game*.
  The list holds every game the app can start (refreshed every 5 minutes).
  While another game runs, the app refuses and says why — a running game is
  never closed from Home Assistant, so no unsaved progress is lost.
- **Game covers**: two image entities, *Cover of chosen game* and *Cover of
  running game*; the same covers appear as the picture of *Game to start*
  and *Running title*. Home Assistant fetches them from the app and passes
  them on, so they also show away from home. Only games of the app's game
  list have a cover; the selection dropdown itself cannot show pictures.
- **Drive temperature**: *M.2 temperature* (the M.2 expansion's own reading;
  consoles without an M.2 show "Unknown") and, disabled by default, *usb0
  temperature*. Needs app 2.5.2 or newer and *Drive telemetry* switched on,
  see the notes. The sensors' attributes say why a drive has no value.
- **Binary sensors**: warning active, safety shutdown active, CPU/SoC
  warning, night mode active, fan sensor available, game running.
- Config flow (UI-based setup, no YAML needed): enter the console's IP
  address and the app's API port.
- Options: poll interval (default 10 s) and **language of the entity names**.

## Language (English / German)

The integration ships in English and German. By default it follows the
language set in Home Assistant. To pick one regardless of that:
Settings → Devices & Services → PS5 Cooling and System Center →
**Configure** → *Language of entity names*: Automatic / Deutsch / English.

The choice applies to the entity names. States such as "On" / "Rest mode"
and the setup dialogs are always shown by Home Assistant in the language of
your user profile.

## Requirements

- A Home Assistant instance (2024.1 or newer), reachable from the PS5 on
  the same network.
- The PS5 app ("PS5 Cooling and System Center - Pro") running on the
  console, with its HTTP API reachable (default port `8086`). The console
  state works without it.

## Installation

### Via HACS (custom repository)

1. HACS → ⋮ → Custom repositories → add this repository's URL, type
   "Integration".
2. Install "PS5 Cooling and System Center", restart Home Assistant.

### Manual

1. Copy `custom_components/ps5_cooling_center` into your Home Assistant
   `config/custom_components/` folder.
2. Restart Home Assistant.

### Setup

Settings → Devices & Services → Add Integration → "PS5 Cooling and System
Center" → enter the PS5's IP address (and port, default `8086`).

## Notes

- Enter the console's **IP address**, not a host name: the app refuses API
  requests whose `Host` is a name it cannot trust.
- **Waking the console from rest mode is not supported.** That needs a
  Remote Play registration; if you need it, run
  [ps5-mqtt](https://github.com/FunkeyFlo/ps5-mqtt) alongside this
  integration.
- Local polling only — no cloud, no credentials. The PS5 app's API has no
  authentication, so only expose it on a trusted local network.
- **CPU load, power, CPU frequency and frame rate show "Unknown"** until
  you switch on two measurements the app leaves off by default:
  *Risk telemetry* (CPU load, power, clocks) and *Frames per second* (frame
  rate, only with a game in front). Either in the app (System page, card
  "Zusatzabfragen", then "Übernehmen") or with the two switches of the same
  name on the device page in Home Assistant (under "Configuration"). The
  switches change the app's own setting. While the app runs a timed
  measurement session, they refuse, so its automatic reset is kept.
- **Drive temperatures** need a third switch, *Drive telemetry* (app: same
  card). It makes the app ask the drives themselves, so the integration
  reads them only while that switch is on in the app, at most once a minute,
  and only from **app 2.5.2** on. Older apps (2.4.0 to 2.5.1) also sent
  commands to USB drives with that switch, which the app's developer suspects
  in a crash while ejecting a drive; there the switch refuses and the drives
  are never asked. With the switch off, the sensors stay unknown and no
  drive is touched.
- **The M.2 temperature** comes from the M.2 expansion itself. **The usb0
  temperature** additionally needs the app's own switch *USB drive
  temperature* (System page, "Zusatzabfragen"); it is off by default and
  Home Assistant deliberately has no switch for it. Many USB enclosures
  report no temperature at all.
- **App versions:** tested on consoles with app 2.5.2 to 2.5.4; for 2.6.0
  the app's changelog and API description were checked. Version 2.5.3 only
  changes how the app ejects drives, 2.5.4 and 2.6.0 add things around game
  images, the file manager and the payload copy. None of that touches the
  endpoints this integration reads, so nothing needs to be done after
  updating the app.
- If temperature/fan entities show as unavailable, the console-side app
  is probably not running, or sensors could not be read on this
  particular console/firmware (same caveats as in the app itself).

## Credits

The console-state query follows the discovery message format used by
[ps5-mqtt](https://github.com/FunkeyFlo/ps5-mqtt) by FunkeyFlo and
andrew-codes and [playactor](https://github.com/dhleong/playactor) by dhleong
(both MIT). No code was copied; the Python implementation is our own.

Which system values, the game start and the payload list to offer was
inspired by [ps5-homeassistant](https://github.com/Marice/ps5-homeassistant)
by Marice (GPL-3.0). No code was taken from it: everything here reads the
PS5 Cooling and System Center app's own API.

## License

MIT — see [LICENSE](LICENSE). This project is independent of, and not
affiliated with, the PS5 Cooling and System Center app's own licensing.
