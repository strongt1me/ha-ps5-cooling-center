# PS5 Cooling and System Center – Home-Assistant-Integration

[English](README.md) | **Deutsch**

Eine eigenständige Home-Assistant-**Custom-Integration**, die Live-Messwerte
von [PS5 Cooling and System Center - Pro](https://github.com/strongt1me/ps5-cooling-system-center-pro)
(einer Payload-App für eine gejailbreakte PS5) über deren vorhandene lokale
HTTP-API abruft und als Home-Assistant-Entitäten bereitstellt.

Dies ist ein eigenes, unabhängiges Projekt. Es verändert den Quellcode der
PS5-App **nicht** und hängt auch nicht davon ab — es spricht nur die
JSON-API an, die die App auf der Konsole bereits bereitstellt
(`GET /api/v1/status`, Standardport `8086`).

## Was enthalten ist

- **Konsolenzustand** (An / Ruhemodus / Aus): direkt von der Konsole über
  ihr Erkennungsprotokoll (UDP 9302) abgefragt – funktioniert also auch,
  wenn die App gerade nicht läuft oder die Konsole im Ruhemodus ist.
  Zusatzangaben: Konsolenname, Kennung, Systemversion, Titel-ID.
- **Knöpfe**: Ruhemodus, Ausschalten und Neustart über die Energie-API der
  App (`POST /api/v1/power`). Kein Remote Play nötig. Nur verfügbar, solange
  die App antwortet.
- **Sensoren**: CPU-/SoC-/Grafikeinheit-Temperatur, höchste Temperatur,
  CPU-Auslastung, Lüfterdrehzahl (gemessen + Ziel), SoC-Leistung,
  CPU-Taktfrequenz, Kühlprofil, laufender Titel/Spielstatus,
  Durchschnitts- und Zieltemperatur.
- **Weitere Sensoren**: Bildrate, GPU-Takt, Leistung (GPU, gesamt), letzter
  Start, freier Speicher (intern, M.2, usb0), laufende Payloads (mit Namen)
  und als Diagnose IP-Adresse, WLAN-Signal, Firmware und App-Version. Die
  Geräteseite zeigt Konsolenmodell und Firmware.
- **Spiel starten**: unter *Spiel zum Starten* auswählen, dann *Spiel
  starten* drücken. Die Liste enthält jedes Spiel, das die App starten kann
  (alle 5 Minuten aktualisiert). Läuft schon ein anderes Spiel, lehnt die
  App ab und sagt warum – ein laufendes Spiel wird aus Home Assistant nie
  beendet, damit kein ungesicherter Fortschritt verloren geht.
- **Spiel-Cover**: zwei Bild-Entitäten, *Cover gewähltes Spiel* und *Cover
  laufendes Spiel*; dieselben Cover erscheinen als Bild bei *Spiel zum
  Starten* und *Laufender Titel*. Home Assistant holt sie bei der App ab und
  reicht sie weiter, daher sind sie auch von unterwegs zu sehen. Ein Cover
  gibt es nur für Spiele aus der Spieleliste der App; die Auswahlliste selbst
  kann keine Bilder zeigen.
- **Laufwerkstemperatur**: *M.2-Temperatur* (die eigene Messung der
  M.2-Erweiterung; Konsolen ohne M.2 zeigen „Unbekannt“) und, ab Werk
  ausgeblendet, *usb0-Temperatur*. Braucht App 2.5.2 oder neuer und
  eingeschaltete *Laufwerkstelemetrie*, siehe Hinweise. Die Attribute der
  Sensoren sagen, warum ein Laufwerk keinen Wert hat.
- **Binäre Sensoren**: Warnung aktiv, Sicherheitsabschaltung aktiv,
  CPU-/SoC-Warnung, Nachtmodus aktiv, Lüftersensor verfügbar, Spiel läuft.
- Einrichtung über die Benutzeroberfläche (kein YAML nötig): IP-Adresse
  der Konsole und API-Port eingeben.
- Optionen: Abfrageintervall (Standard 10 s) und **Sprache der
  Entitätsnamen**.

## Sprache (Deutsch / Englisch)

Die Integration bringt Deutsch und Englisch mit. Standardmäßig folgt sie der
in Home Assistant eingestellten Sprache. Um unabhängig davon eine zu wählen:
Einstellungen → Geräte & Dienste → PS5 Cooling and System Center →
**Konfigurieren** → *Sprache der Entitätsnamen*: Automatisch / Deutsch /
English.

Die Wahl gilt für die Entitätsnamen. Zustände wie „An“ / „Ruhemodus“ und die
Einrichtungsdialoge zeigt Home Assistant immer in der Sprache deines
Benutzerprofils.

## Voraussetzungen

- Eine laufende Home-Assistant-Instanz (ab Version 2024.1), die die PS5 im
  selben Netzwerk erreichen kann.
- Die PS5-App („PS5 Cooling and System Center - Pro“) muss auf der Konsole
  laufen, ihre HTTP-API muss erreichbar sein (Standardport `8086`). Der
  Konsolenzustand funktioniert auch ohne sie.

## Installation

**Über HACS:** HACS → ⋮ → Benutzerdefinierte Repositories → die Adresse
dieses Repositorys eintragen, Typ „Integration“. Dann „PS5 Cooling and
System Center“ installieren und Home Assistant neu starten.

**Manuell:** `custom_components/ps5_cooling_center` in den Ordner
`config/custom_components/` der Home-Assistant-Installation kopieren und
Home Assistant neu starten.

**Einrichten:** Einstellungen → Geräte & Dienste → Integration hinzufügen →
„PS5 Cooling and System Center“ → IP-Adresse der Konsole eingeben (Port
Standard `8086`).

## Hinweise

- Die **IP-Adresse** der Konsole eintragen, keinen Hostnamen: Die App lehnt
  API-Anfragen mit einem Namen ab, dem sie nicht trauen kann.
- **Aufwecken aus dem Ruhemodus geht nicht.** Dafür bräuchte es eine
  Remote-Play-Registrierung; wer das braucht, kann zusätzlich
  [ps5-mqtt](https://github.com/FunkeyFlo/ps5-mqtt) betreiben.
- Rein lokale Abfrage, keine Cloud, keine Zugangsdaten. Die API der
  PS5-App hat keine Authentifizierung — deshalb nur in einem
  vertrauenswürdigen lokalen Netzwerk verwenden.
- **CPU-Auslastung, Leistung, CPU-Taktfrequenz und Bildrate zeigen
  „Unbekannt“**, bis zwei Messungen eingeschaltet sind, die die App ab Werk
  aus hat: *Risikotelemetrie* (CPU-Auslastung, Leistung, Takte) und *Bilder
  pro Sekunde* (Bildrate, nur mit einem Spiel im Vordergrund). Entweder in
  der App (Seite System, Karte „Zusatzabfragen“, dann „Übernehmen“) oder mit
  den beiden gleichnamigen Schaltern auf der Geräteseite in Home Assistant
  (unter „Konfiguration“). Die Schalter ändern die Einstellung der App
  selbst. Läuft in der App gerade eine zeitlich begrenzte Messung, lehnen sie
  ab, damit deren automatische Rückstellung erhalten bleibt.
- **Laufwerkstemperaturen** brauchen einen dritten Schalter,
  *Laufwerkstelemetrie* (App: dieselbe Karte). Damit fragt die App die
  Laufwerke selbst ab. Die Integration liest sie deshalb nur, solange der
  Schalter in der App an ist, höchstens einmal pro Minute und erst ab
  **App 2.5.2**. Ältere Apps (2.4.0 bis 2.5.1) schickten mit diesem Schalter
  auch Befehle an USB-Laufwerke, was der Entwickler der App bei einem Absturz
  beim Auswerfen vermutet; dort lehnt der Schalter ab, und die Laufwerke
  werden nie abgefragt. Ist der Schalter aus, bleiben die Sensoren unbekannt,
  und kein Laufwerk wird angefasst.
- **Die M.2-Temperatur** kommt von der M.2-Erweiterung selbst. **Die
  usb0-Temperatur** braucht zusätzlich den eigenen Schalter der App
  *USB-Laufwerkstemperatur* (Seite System, „Zusatzabfragen“); er ist ab Werk
  aus, und Home Assistant hat dafür bewusst keinen Schalter. Viele
  USB-Gehäuse melden gar keine Temperatur.
- **App-Versionen:** an Konsolen erprobt mit App 2.5.2 bis 2.5.4; bei 2.6.0
  wurden Änderungsliste und API-Beschreibung der App geprüft. Version 2.5.3
  ändert nur das Auswerfen von Laufwerken, 2.5.4 und 2.6.0 betreffen
  Spiel-Abbilder, den Dateimanager und das Kopieren von Payloads. Nichts
  davon berührt die Endpunkte, die diese Integration liest, nach einem
  Update der App ist also nichts zu tun.
- Wenn Temperatur-/Lüfter-Entitäten als „nicht verfügbar“ erscheinen,
  läuft die App auf der Konsole wahrscheinlich nicht, oder die Sensoren
  lassen sich auf dieser Konsole/Firmware nicht auslesen (dieselben
  Einschränkungen wie in der App selbst).

## Danksagung

Den Konsolenzustand fragt die Integration nach dem Nachrichtenformat von
[ps5-mqtt](https://github.com/FunkeyFlo/ps5-mqtt) (FunkeyFlo, andrew-codes)
und [playactor](https://github.com/dhleong/playactor) (dhleong) ab, beide
MIT. Es wurde kein Code übernommen; die Python-Umsetzung ist eigenständig.

Welche Systemwerte, der Spielstart und die Payload-Liste angeboten werden,
ist angeregt von [ps5-homeassistant](https://github.com/Marice/ps5-homeassistant)
von Marice (GPL-3.0). Code wurde daraus nicht übernommen: Alles hier liest
die eigene API der App PS5 Cooling and System Center.

## Lizenz

MIT — siehe [LICENSE](LICENSE). Dieses Projekt ist unabhängig von der
Lizenz der App PS5 Cooling and System Center.
