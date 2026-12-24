# Miezi für Windows

Die Windows-Version ist die älteste und die Referenz: `windows/miezi.py` braucht **nur die
Standardbibliothek** – Python bringt Tkinter mit, zusätzliche Pakete sind nicht nötig.
Zurück zu [Miezi – Desktop-Pet](../README.md).

## Starten und bauen

```
python windows\miezi.py                      # direkt aus dem Quelltext
windows\build.cmd                            # baut windows\Miezi.exe
python windows\miezi.py --preview bild.png schwarz mittel        # Vorschaubild einiger Posen
python windows\miezi.py --preview bild.png schwarz mittel #8c8c94  # dasselbe in einer Fellfarbe
```

Die EXE ist eigenständig, auf dem Ziel-PC wird kein Python gebraucht. Sie erscheint beim
Start am Mauszeiger und huepft von dort zu ihrem Platz.

`windows\build.cmd` erledigt alles in einem Schritt und bricht beim ersten Fehler ab:

1. PyInstaller prüfen, bei Bedarf `pip install --user pyinstaller`
2. `tools\convert_sheet.py --all` – Figuren aus `art\<figur>\` umwandeln
3. `tools\make_overview.py` und `tools\make_icon.py` – Posen-Übersicht und Programm-Icon neu
4. PyInstaller `--onefile --noconsole`, Zwischendateien nach `%TEMP%\miezi-build`,
   die fertige EXE direkt nach `windows\`

Das Skript ist eine `.cmd` und kein PowerShell-Skript, weil PowerShell-Skripte per
Gruppenrichtlinie gesperrt sein können.

## Modi

| Modus (Rechtsklick-Menü) | Verhalten |
|---|---|
| **Edge-Browser** | läuft oben auf dem Edge-Fenster; ist das Fenster maximiert, in der Tab-Leiste – die Fensterknöpfe bleiben frei. Ohne offenes Edge-Fenster wartet sie auf dem zweiten Monitor |
| **Monitor N** | läuft auf der Taskleisten-Kante des gewählten Monitors |
| **Vollbild** | bei echtem Vollbild (Video, F11) versteckt sie sich |

Linksklick streichelt (Herz, kleiner Hüpfer), Ziehen hebt sie hoch und setzt sie ab.

## Auf dem Desktop

| | |
|---|---|
| Einstellungen | `%APPDATA%\Miezi\settings.json` |
| Fehlerprotokoll | `%APPDATA%\Miezi\error.log` (bei über 512 KB wird nach `error.log.1` verschoben) |
| Autostart | Eintrag unter `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` – im Menü anzuschalten, keine Registry-Handarbeit |
| Transparenz | Schlüsselfarbe `#ff00ff`: Tk unter Windows kann keine Alpha-Bilder in einem transparenten Fenster, also wird Magenta durchsichtig gezeichnet. Deshalb darf in den Figuren kein echtes Magenta vorkommen |

## Unsigned: SmartScreen

Die heruntergeladene `Miezi.exe` ist unsigniert. Beim ersten Start warnt SmartScreen →
**„Weitere Informationen“ → „Trotzdem ausführen“**. Das ist bei Projekten ohne
Zertifikat normal und im Release-Text dokumentiert.
