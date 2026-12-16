# -*- mode: python ; coding: utf-8 -*-
# Baut linux/dist/Miezi (Ein-Datei-Binary). Aufgerufen von linux/build.sh
# (von dort im Ordner linux/). Auf dem Ziel-Netbook gebaut: alte glibc =
# laeuft auch auf aelteren Distros. Kein Console-Fenster, keine Upx.
import os

block = os.path.dirname(os.path.abspath(SPEC))

a = Analysis(
    [os.path.join(block, "miezi_linux.py")],
    pathex=[os.path.join(block, "..", "common")],
    binaries=[],
    datas=[],
    hiddenimports=["sprites.orange", "sprites.schwarz"],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter.test", "unittest", "pydoc_data"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="Miezi",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)
