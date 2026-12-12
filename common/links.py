"""Links rund um Miezi: Projektseite bei Pikasso und das GitHub-Repository.

Beide Apps (``windows/miezi.py`` und ``macos/miezi_mac.py``) holen sich die Adressen
und den Oeffnen-Helfer hierher und haengen sie im Rechtsklick-Menue unter **Info** an.
Ein Ort fuer die Adressen, damit beide Plaattformen gleich bleiben.
"""
import subprocess
import sys
import webbrowser

# Ausfueehrliche Projektseite mit Bildern und Download-Knoepfen.
WEB_URL = "https://pikasso.eu.org/miezi-desktop-pet.html"
# Quelltext, Issues und die fertigen Releases.
GITHUB_URL = "https://github.com/pikasso-eu/miezi-desktop-pet"
# Die uebergeordnete Pikasso-Seite mit allen Projekten (in der README verlinkt).
SITE_URL = "https://pikasso.eu.org/"


def open_url(url):
    """Adresse im Standard-Browser oeffnen. Laeuft dabei etwas nicht, bleibt die
    Katze still - ein Link darf das Programm nie beenden."""
    try:
        if sys.platform == "darwin":
            # /usr/bin/open ohne AppleScript: fragt keine Automationsrechte nach und
            # funktioniert auch in der gefrorenen .app ohne Terminal.
            subprocess.Popen(["/usr/bin/open", url])
        else:
            webbrowser.open(url)
    except Exception:
        pass
