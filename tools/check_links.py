#!/usr/bin/env python3
"""Prueft alle relativen Links in den Markdown-Dateien des Repos.

Prueft: fuehrt der Pfad auf eine existierende Datei oder einen Ordner, und existiert die
Ueberschrift (#anker), falls angegeben. Ignoriert http(s)-, mailto- und Seite-internal-Links.
Aufruf:  python3 tools/check_links.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".venv", ".venv-build", ".git", "node_modules", "build", "dist", ".tmp",
             "github-profiles", "__pycache__"}
LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def slug(text):
    """GitHub-Anker: Kleinbuchstaben, Punkte/Bindestriche bleiben, Leerzeichen -> Bindestrich."""
    t = text.strip().lower()
    t = re.sub(r"[^\wäöüÄÖÜß\- ]", "", t)
    return t.replace(" ", "-")


def headings(path):
    out = set()
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                m = HEADING.match(line)
                if m:
                    out.add(slug(m.group(2)))
    except (OSError, UnicodeDecodeError):
        pass
    return out


def main():
    broken = []
    checked = 0
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if not name.endswith(".md"):
                continue
            md = os.path.join(dirpath, name)
            rel_md = os.path.relpath(md, ROOT)
            with open(md, encoding="utf-8") as fh:
                text = fh.read()
            for label, target in LINK.findall(text):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path, _, anchor = target.partition("#")
                resolved = os.path.normpath(os.path.join(dirpath, path)) if path else md
                if not resolved.startswith(ROOT):
                    # fuehrt aus dem Repo heraus: eine GitHub-Adresse wie ../../releases,
                    # die auf der Releases-Seite des Repos landet – keine Datei
                    continue
                checked += 1
                if not os.path.exists(resolved):
                    broken.append(f"{rel_md}: [{label}]({target})  -> fehlt: {path}")
                    continue
                if anchor and os.path.isfile(resolved):
                    if slug(anchor) not in headings(resolved):
                        broken.append(f"{rel_md}: [{label}]({target})  -> Ueberschrift "
                                      f"'{anchor}' nicht gefunden in {os.path.relpath(resolved, ROOT)}")
    print(f"{checked} relative Links geprueft")
    if broken:
        print("\n".join(broken))
        print(f"\n{len(broken)} defekte Links")
        return 1
    print("alle Links in Ordnung")
    return 0


if __name__ == "__main__":
    sys.exit(main())
