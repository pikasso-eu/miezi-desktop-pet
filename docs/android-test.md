# Miezi für Android – Prüfkette nach dem Review-Umbau

Stand 24.12.2026, nach `docs/android-review.md`. Gebaut ist grün (`assembleDebug`,
`assembleRelease` mit R8, `testDebugUnitTest` 10/10, `lintRelease` = *No issues found*).
Was darunter liegt, ist **auf echten Geräten zu prüfen** – der Emulator war in dieser
Session nicht verfügbar, und mehrere Punkte (HyperOS-Vollbild, Predictive Back,
Insets) sind genau dort anders.

`adb`-Kürzel: `A="adb -s <gerät>"`. Direktwege in die App:
`$A shell am start -n org.eu.pikasso.miezi/.MainActivity --es page settings`.

---

## 1. Zurück-Navigation (der wichtigste Punkt)

| # | Schritt | Erwartung |
|---|---------|-----------|
| 1.1 | Auf Android 13/14/15/16: Startseite → Einstellungen → System-„zurück" | landet auf der Startseite, App bleibt offen |
| 1.2 | Farb-Mischer öffnen → System-„zurück" | landet auf den Einstellungen |
| 1.3 | Onboarding Schritt 3 → System-„zurück" | Schritt 2 (Gesten), dann 1, dann 0 |
| 1.4 | Startseite → System-„zurück" | App geht in den Hintergrund, **Katze läuft auf dem Schirm weiter** |
| 1.5 | Android 9–12 (falls ein solches Gerät da ist) | dieselben Sprünge über die alte `onBackPressed()`-Bahn |

Warum das jetzt funktioniert: `OnBackInvokedDispatcher` meldet den Rückruf,
`enableOnBackInvokedCallback="true"` schaltet Predictive Back auch auf 13–15 scharf.
**Sieht man etwas Flackerndes beim Zurücktipp?** Dann ist die Predictive-Back-Vorschau
aktiv – Inhalte springen dabei eine Ebene zurück, das ist gewollt.

## 2. Takt und Akku

- **2.1 Bildschirmtastertest:** Katze läuft → Bildschirm aus → 1 Minute warten → an.
  Sie sitzt/schläft noch und läuft weiter. Im Logcat darf während des Aus **kein**
  `Miezi`-Tick erscheinen (`adb logcat -s Miezi`).
- **2.2 Ruhetakt:** im Sitzen/Schlafen läuft der Takt mit 10 Hz. Sichtbar prüfen:
  Blinzeln (alle ~3,5 s) und das Zzz-Atmen müssen noch da sein, aber minimal weniger
  flüssig. Laufen, Springen, Hochheben: volle 20 Hz, keine Ruckler.
- **2.3 Schlaf-Stunden:** `Einstellungen` → „x h geschlafen" zählt jetzt nur noch,
  **während der Bildschirm an ist**. Nachtschlaf wird also nicht mehr gutgeschrieben –
  Absicht, bitte als Verhalten akzeptieren oder als eigene Zahl zurückholen.
- **2.4 Schreibvorgänge:** `adb shell dumpsys batterystats --charged org.eu.pikasso.miezi`
  – die „wake lock"- und „job"-Zahlen sollten gegenüber dem alten Stand deutlich
  kleiner sein. Kein `last_beat`-Schreiben mehr.

## 3. Verstecken und Vollbild

- **3.1** Long-Press an der Katze → „Kurz verstecken (15 min)": Toast „Miezi versteckt
  sich bis HH:MM", Katze weg, **Takt steht still** (Logcat still).
- **3.2** Startseite der App zeigt „Wieder zeigen" → Katze ist sofort zurück und
  springt auf ihre Etage.
- **3.3** Meldung aufgezogen → vierte Aktion heißt jetzt „Wieder zeigen".
- **3.4** 15 min abwarten (oder die Zeit in `Prefs.hideUntil` heruntersetzen): sie kommt
  von allein zurück.
- **3.5 Vollbild – Standardfall (Schalter aus, das ist der Auslieferungszustand):**
  YouTube/Spiel im echten Vollbild → **Katze bleibt sichtbar**. Der Rückzug ist eine
  Einstellung und kommt nicht von selbst; randlos zeichnet heute fast jede App.
- **3.6 Vollbild – zugeschaltet:** Einstellungen → „Bei Vollbild ausblenden" an →
  dieselbe App: Katze verschwindet binnen ~2 s; Vollbild verlassen → sie ist wieder da.
  Beim **Ausschalten** muss sie sofort zurückkommen, auch mitten im Vollbild
  (`applySettings()` bewertet neu).
- **3.7 HyperOS ist hier der Fall, den ich nicht prüfen konnte:** wenn dort das
  Statusbar-Inset nie 0 wird, passiert auch mit Schalter nichts – sie bleibt sichtbar.
  Ebenso wichtig: **kein Flackern** beim App-Start oder bei Rotation (der Poll alle 2 s
  kann einen Übergang mit 0/0 erwischen; dann fehlt sie kurz).
- **3.8** Auf der oberen Etage im Fledermaus-Modus dasselbe Spiel (dort liegt das
  Effektband unten, die Beschneidung ist gespiegelt).

## 4. Rahmen am Körper (tote Zone)

- **4.1** Katze „groß" über die Tab-Leiste einer App setzen und **durch** die Fläche
  über ihrem Kopf auf den Knopf darunter tippen → der Tipp kommt jetzt an.
- **4.2** Streicheln: Herz erscheint und ragt **vollständig** über den Körper hinaus
  (in dem Moment wächst der Rahmen wieder auf das alte Maß).
- **4.3** Zzz im Schlaf auf beiden Etagen und im Fledermaus-Modus: nichts abgeschnitten,
  nichts flackert.
- **4.4** Körper selbst an allen Bildrändern: keine abgeschnittene Ohren, keine
  verschobene Fußlinie auf der Navigationsleiste.

## 5. Sprache und Texte

- **5.1** Telefon auf Französisch/Spanisch stellen → App ist **Englisch** (vorher Deutsch).
- **5.2** Deutsch → überall „Größe", „groß", „Weiß" (kein „Grösse"/„gross"/„Weiss" mehr).
- **5.3** Onboarding hat jetzt vier Schritte; die Fortschrittspunkte sind vier.
- **5.4** Einstellungen → „Die Katze anfassen" zeigt die Gesten-Karte; darunter die
  beiden Schalter (Autostart, „Bei Vollbild ausblenden") mit dem Erklärungssatz.
- **5.5** Englisch gegenlesen (laut Review Erstübersetzung) – insbesondere
  `home_battery_hint` und `stats_reset_body`.

## 6. Bedienungshilfen

- **6.1** TalkBack an, Startseite: der Pfeil heißt „Zurück", die Figurenkarten nennen
  die Figur, der gewählte Teller wird als „ausgewählt" angesagt.
- **6.2** Kontrast: Primärknöpfe sind jetzt dunkler (`#8F6420`). Wirkt das Design noch
  warm genug? (Bewusste Entscheidung gegen das helle Bernstein.)
- **6.3** Optionale Zeilen (Akku, Meldungen) zeigen ein graues „Aus" statt rot „✗ Noch
  nicht" – nur „Über andere Apps" bleibt rot, wenn fehlt.
- **6.4 Insets:** Drei-Tasten-Navigation **und** Schriftgröße 200 % → unten liegt kein
  Text mehr unter der Navigationsleiste, oben nicht unter der Statusbar.

## 7. Dienst, Meldung, Backup

- **7.1** Auf der Meldung tippen → die App öffnet sich (vorher: nichts).
- **7.2** Figur wechseln → Meldung nennt den neuen Namen („Pixel-Katze läuft · …").
- **7.3** Meldungstext: „… läuft · tippen für Einstellungen" (verspricht nichts mehr).
- **7.4** Reset der Zähler fragt vorher nach.
- **7.5** Info-Dialog: „Interne Meldungen kopieren" erscheint nur, wenn etwas lief;
  der Text geht in die Zwischenablage.
- **7.6** Autostart nach Neustart prüfen (HyperOS: Autostart in den App-Infos nötig).
- **7.7** Kein Backup mehr: `adb shell bmgr backupnow org.eu.pikasso.miezi` meldet, dass
  nichts gesichert wird – die App ist mit `allowBackup="false"` gebaut. Figur und Zähler
  beginnen auf einem zweiten Gerät also bei null (absichtlich, siehe
  `docs/android-play-console.md` Teil 3).
- **7.8** Neues Launcher-Icon: auf dem Startbildschirm prüfen, ob **Herzspitze und Ohren**
  ganz bleiben – einmal in der runden und in der abgerundeten Launcher-Form. Und das
  Einfarbige Icon (Android 13+, „Themed icons") antesten: dort muss die schwarze
  Silhouette der sitzenden Katze stehen, ohne Fellfarben. Vorschau ohne Gerät:
  `/tmp/icon-masken.png` von `tools/make_android_icon.py`.
- **7.9** Statusleisten-Icon: mit laufender Katze muss **links neben der Uhr die sitzende
  Katze mit dem Herz** stehen (24 dp, schwarz auf hellem Grund). Fehlt es, ist der Kanal
  unter `DEFAULT` gefallen – unterhalb dieser Stufe zeichnet Android kein Icon.
- **7.10** Kontrast der Systemleisten: Uhr, Netz und Akku müssen auf dem Papierton
  **dunkel** stehen. Auf dem Emulator war die Uhr weiss auf `#fbf6ec` – kaum zu lesen;
  seit `setSystemBarsAppearance(APPEARANCE_LIGHT_STATUS_BARS …)` in `MainActivity` ist sie
  dunkel. Auf HyperOS gegenprüfen, Xiaomi biegt Systemleisten gern selbst um.

- **7.11** Kanalwechsel am echten Gerät: die Kanal-ID ist auf `miezi.v2` gestiegen. Auf
  einem Handy, das die vorige Fassung kennt, pruefen, dass der alte Kanal fort und der neue
  richtig gestellt ist – Importance und Sound lassen sich nach der Anlage **nicht** aendern
  (`createNotificationChannel` schreibt nur Name, Beschreibung und Gruppe fort), darum
  haette ein reines Umbiegen auf `DEFAULT` auf einem Upgrade-Geraet nichts gebracht:

  ```sh
  adb shell dumpsys notification --noredact | grep -o "mId='miezi[^']*'.\{0,90\}"
  # erwartet: nur miezi.v2 mit mImportance=3, mSound=null, mShowBadge=false
  ```

- **7.12** HyperOS laesst adb nicht tippen: `input tap` antwortet mit
  `SecurityException: Injecting input events requires … INJECT_EVENTS`. Ohne den Schalter
  **Entwickleroptionen → „USB-Debugging (Sicherheitseinstellungen)"** bleibt adb auf
  Screenshots, `dumpsys`, `am start` und `appops` beschraenkt – Antippen muss der Nutzer.
  Mit dem Schalter laeuft die ganze Kette von der Konsole aus (auch Wischen).

- **7.13** Hase: in den Einstellungen müssen **vier** Figurenkarten stehen (Katze,
  Pixel-Katze, Esel, Hase – die Liste kommt jetzt aus dem Manifest). Umstellen und
  zuschauen, wie er geht: er muss **hoppeln**, also kurz halten und dann einen Satz
  machen. Gleitet er gleichmäßig weiter, ist `gait` nicht durchgekommen
  (`adb shell dumpsys` hilft nicht – sehen reicht). Und nach dem Streicheln muss der
  Freudenhüpfer das gestreckte Bild zeigen (`walk3`), nicht das sitzende.

## 7a. Geratestand

Gerät: Xiaomi (Modell `2306EPN60G`) mit **Android 16 (API 36)**, HyperOS
`OS3.0.302.0.WMFMIXM` – dasselbe Niveau wie `targetSdk`. 1220×2712 bei 480 dpi
(406×904 dp), Systemschrift 1,0.

**Der Endtest läuft auf dem signierten Release-APK** (1.0.0, `app-release.apk`). Der
Debug-Schluessel der vorigen Fassung blockiert das Überspielen
(`INSTALL_FAILED_UPDATE_INCOMPATIBLE`), also vorher `adb uninstall` – **app-settings dürfen
dabei verloren gehen, der Nutzer hat das ausdrücklich gewünscht** (auch künftig kein
Prefs-Backup vor dem Aufspielen). Seit dem Release-Lauf auf dem Gerät: Onboarding zeichnet
die Katze, `sprites/schwarz.json` parst also durch R8 hindurch, kein Absturz im
crash-Buffer. Overlay-Recht vorab gesetzt: `adb shell appops set org.eu.pikasso.miezi
SYSTEM_ALERT_WINDOW allow` – damit zeigt Schritt 1 „Gewährt" und die Katze startet.

Der Direktweg in die Einstellungen funktioniert auch vor dem Onboarding
(`am start -n org.eu.pikasso.miezi/.MainActivity --es page settings`), nützlich für
Screenshots. `run-as` geht auf dem Release-Bau **nicht** (nicht debugbar), Prefs lassen
sich von der Konsole also nicht mehr biegen.

## 8. Release-Bau (R8 ist neu)

```sh
cd android && ./gradlew assembleRelease        # mit keystore.properties: signiert
```
- **8.1** Die Release-APK auf ein Gerät: `adb install -r
  app/build/outputs/apk/release/app-release.apk` (Testgerät erlaubt das). Sie ist jetzt
  mit dem Upload-Key signiert (`android/miezi-upload.jks`, nicht im Repository).
- **8.2** Damit komplett durchklicken: Onboarding, alle vier Figuren, alle Fellfarben,
  Mischer, Menü an der Katze, Meldung, Autostart. R8 entfernt Code – der Code kennt
  keine Reflexion, aber „kennt" hat man auch vorher geglaubt.
- **8.3** `./gradlew bundleRelease` liefert das AAB für den Store.

---

## Was sich an den Play-Angaben ändert (gegenüber dem Review)

- **Keine neue Berechtigung** – im Gegenteil: `REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`
  ist weg, damit ist der C.1-2-Punkt erledigt.
- **Datensicherheit** unverändert „keine Daten erhoben, keine geteilt". Der neue
  Fehler-Ringpuffer verlässt das Gerät nie (nur manuelles Kopieren in eine Mail).
- **FGS-Erklärung „specialUse"** (C.1-3) bleibt Pflicht – Begründung und Video sind
  unverändert nötig.
- **Standard-Englisch** bedeutet: Store-Listing de/en wie geplant, die App zieht jetzt
  aber überall Englisch als Rückfall.
- **Testpflicht 14 Tage / 12 Tester** (C.1-12) und **Händleradresse** (C.1-11) sind
  weiter die zeitkritischen Punkte – die Tester laufen dem Code davon.
