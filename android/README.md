# Miezi für Android

Neben dem Desktop-Pet in Python gibt es eine **eigene App für Android** – dieselben
Figuren, derselbe Renderer, in Kotlin neu geschrieben. Zurück zu
[Miezi – Desktop-Pet](../README.md).

| | |
|---|---|
| Paket | `org.eu.pikasso.miezi` |
| Sprache | Kotlin, **ohne AndroidX** – nur `android.app.Activity` und Framework-Views, alles programmatisch gebaut |
| SDK | `minSdk 28` (Android 9), `compileSdk` / `targetSdk` 36 |
| Stand | `versionCode 2`, `versionName 1.3.1` – Hasen-Posen nachgearbeitet, Meldungs-/Akku-Tipps führen hin; Version an Desktop-Tag v1.3.1 angeglichen |
| Renderer | `Sprites.kt` ist der Port von `compose()` und `recolor()` aus `common/characters.py` |
| Geprüft auf | Emulator API 36 (Pixel 8, 1080 × 2400, Density 2,625) und einem Xiaomi-Handy mit Android 16 |

## Bauen

Die Sprites kommen aus dem Python-Teil, deshalb läuft die Kette in zwei Schritten aus dem
Repo-Stamm:

```
python tools/convert_sheet.py --all                 # art/<figur>/ -> common/sprites/<figur>.py
.venv/bin/python tools/export_sprites_android.py    # common/sprites/*.py -> assets/sprites/*.json + manifest.json
cd android
./gradlew assembleDebug testDebugUnitTest lintRelease   # die tägliche Kette
./gradlew assembleRelease bundleRelease                 # APK und AAB
```

`export_sprites_android.py --check` prüft ohne zu schreiben (Namen aus `CHARACTER`,
Zeilenhöhen, Palette, `HEAD`- und `FX_COL`-Anker). Die `manifest.json` trägt
Schlüsselfarbe, Fellfarben-Menü und Reihenfolge; `MainActivity` liest die Figurenliste
daraus – ein neues Tier ist damit auch auf dem Handy sichtbar, ohne Code.

**Signatur liegt nicht im Repository:** eine `android/keystore.properties` (in
`.gitignore`) nennt `storeFile`/`storePassword`/`keyAlias`/`keyPassword`. Fehlt die Datei,
entsteht der Release-Bau unsigniert.

**Die GitHub-CI baut kein Android** – `.github/workflows/ci.yml` prüft Python-Syntax, alle
Bildstreifen und die Jagd-Logik. Gradle läuft lokal.

## Tests

`app/src/test/kotlin/org/eu/pikasso/miezi/SpritesGoldenTest.kt` rendert dieselben Posen wie
`miezi_linux.py --preview` und vergleicht Pixel für Pixel gegen den Python-Sheet. Der
Renderer ist damit nachweislich identisch, nicht nur ähnlich. `Png.kt` liest die
Golden-PNGs mit einem eigenen Mini-Decoder, weil `javax.imageio` in `android.jar`
nicht existiert.

## Was die App kann

Overlay über allen Apps (`SYSTEM_ALERT_WINDOW`), Katze läuft, sitzt, schläft, blinzelt,
hüpft, lässt sich streicheln und tragen; vier Figuren mit je eigener Fellfarbe;
Autostart nach Neustart; englische und deutsche Texte (Englisch ist Standard).

Die Doku dazu liegt in `docs/`:

| Dokument | Inhalt |
|---|---|
| [android-app.md](../docs/android-app.md) | was die App kann und welche Widrigkeiten aufgetaucht sind |
| [android-port.md](../docs/android-port.md) | Architektur, Meilensteine, Sprite-Pipeline Python → Kotlin |
| [android-review.md](../docs/android-review.md) | das Review vor dem Store und sein Abarbeitungsstand |
| [android-test.md](../docs/android-test.md) | Prüfschritte auf Emulator und Handy |
| [android-play-console.md](../docs/android-play-console.md) | Store-Texte: specialUse-Begründung, Datensicherheit, IARC, Kurz- und Langbeschreibung |

## Zwei Dinge, die leicht verwirren

- **Benachrichtigung.** Der Kanal heißt `miezi.v2` (der alte `miezi` liegt auf LOW und wird
  gelöscht). Sichtbar ist er erst ab `IMPORTANCE_DEFAULT` – deshalb steht er dort, ist aber
  ausdrücklich tonlos und ohne Launcher-Punkt: sichtbar, trotzdem still. Tippen öffnet die App.
- **Kein Backup.** `android:allowBackup="false"`: die Einstellungen samt Zählern bleiben auf
  dem Gerät. Wer das Handy wechselt, fängt bei Miezi bei null an – der Preis dafür, dass
  „Datensicherheit“ in der Play Console eine ehrliche Antwort hat.
