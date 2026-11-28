# PS5 Cooling and System Center – Home Assistant Integration

[Deutsche Version unten / German version below](#deutsch)

A standalone Home Assistant **custom integration** that reads live sensor
data from [PS5 Cooling and System Center - Pro](https://github.com/strongt1me/ps5-cooling-and-system-center)
(a jailbroken-PS5 payload app) over its existing local HTTP API, and exposes
it as Home Assistant entities.

This is its own, independent project. It does **not** modify or depend on
the PS5 app's source tree — it only talks to the JSON API the app already
serves on the console (`GET /api/v1/status`, default port `8086`).

## What you get

- **Sensors**: CPU/SoC/GPU temperature, hottest temperature, CPU load,
  fan speed (measured + target), SoC power, CPU frequency, cooling
  profile, currently running game title/state, average and target
  temperature.
- **Binary sensors**: warning active, safety shutdown active, CPU/SoC
  warning, night mode active, fan sensor available, game running.
- Config flow (UI-based setup, no YAML needed): enter the console's IP
  address and the app's API port.
- Options flow to change the poll interval (default 10 s).

Most of the above comes straight from the app's `/api/v1/status`
endpoint, which is already always-on while the app runs on the console —
no extra setup needed on the PS5 side.

## Requirements

- A Home Assistant instance (2024.1 or newer), reachable from the PS5 on
  the same network.
- The PS5 app ("PS5 Cooling and System Center - Pro") running on the
  console, with its HTTP API reachable (default port `8086`).

## Installation

### Via HACS (custom repository)

1. HACS → Integrations → ⋮ → Custom repositories → add this repository's
   URL.
2. Install "PS5 Cooling and System Center", restart Home Assistant.

### Manual

1. Copy `custom_components/ps5_cooling_center` into your Home Assistant
   `config/custom_components/` folder.
2. Restart Home Assistant.
3. Settings → Devices & Services → Add Integration → "PS5 Cooling and
   System Center" → enter the PS5's IP address (and port, default
   `8086`).

## Notes

- Local polling only — no cloud, no credentials. The PS5 app's API has no
  authentication, so only expose it on a trusted local network.
- If temperature/fan entities show as unavailable, the console-side app
  is probably not running, or sensors could not be read on this
  particular console/firmware (same caveats as in the app itself).

## License

MIT — see [LICENSE](LICENSE). This project is independent of, and not
affiliated with, the PS5 Cooling and System Center app's own licensing.

---

## Deutsch

Eine eigenständige Home-Assistant-**Custom-Integration**, die Live-Messwerte
von "PS5 Cooling and System Center - Pro" (einer Payload-App für eine
gejailbreakte PS5) über deren vorhandene lokale HTTP-API abruft und als
Home-Assistant-Entitäten bereitstellt.

Dies ist ein eigenes, unabhängiges Projekt. Es verändert den Quellcode der
PS5-App **nicht** und hängt auch nicht davon ab — es spricht nur die
JSON-API an, die die App auf der Konsole bereits bereitstellt
(`GET /api/v1/status`, Standardport `8086`).

### Was enthalten ist

- **Sensoren**: CPU-/SoC-/Grafikeinheit-Temperatur, höchste Temperatur,
  CPU-Auslastung, Lüfterdrehzahl (gemessen + Ziel), SoC-Leistung,
  CPU-Taktfrequenz, Kühlprofil, laufender Titel/Spielstatus,
  Durchschnitts- und Zieltemperatur.
- **Binäre Sensoren**: Warnung aktiv, Sicherheitsabschaltung aktiv,
  CPU-/SoC-Warnung, Nachtmodus aktiv, Lüftersensor verfügbar, Spiel läuft.
- Einrichtung über die Benutzeroberfläche (kein YAML nötig): IP-Adresse
  der Konsole und API-Port eingeben.
- Nachträglich einstellbares Abfrageintervall (Standard 10 s).

### Voraussetzungen

- Eine laufende Home-Assistant-Instanz (ab Version 2024.1), die die PS5 im
  selben Netzwerk erreichen kann.
- Die PS5-App ("PS5 Cooling and System Center - Pro") muss auf der Konsole
  laufen, ihre HTTP-API muss erreichbar sein (Standardport `8086`).

### Installation

**Über HACS:** eigenes Repository hinzufügen, "PS5 Cooling and System
Center" installieren, Home Assistant neu starten.

**Manuell:** `custom_components/ps5_cooling_center` in den Ordner
`config/custom_components/` der Home-Assistant-Installation kopieren, Home
Assistant neu starten, dann unter Einstellungen → Geräte & Dienste →
Integration hinzufügen → "PS5 Cooling and System Center" die IP-Adresse
der Konsole eingeben.

### Hinweise

- Rein lokale Abfrage, keine Cloud, keine Zugangsdaten. Die API der
  PS5-App hat keine Authentifizierung — deshalb nur in einem
  vertrauenswürdigen lokalen Netzwerk verwenden.
- Wenn Temperatur-/Lüfter-Entitäten als „nicht verfügbar" erscheinen,
  läuft die App auf der Konsole wahrscheinlich nicht, oder die Sensoren
  lassen sich auf dieser Konsole/Firmware nicht auslesen (dieselben
  Einschränkungen wie in der App selbst).
