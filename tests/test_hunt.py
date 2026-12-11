"""Logiktest für common/hunt.py: Jagdstart, Ziel erreichen, Beobachten, Ausweichen, Abbruch.

Läuft ohne Tk und ohne Bildschirmausgabe, auch im CI (python tests/test_hunt.py).
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"))
from hunt import MouseHunt, STILL, COOLDOWN, HUNT_MAX  # noqa: E402


class FakePet:
    def __init__(self):
        self.x, self.y = 500, 100
        self.w, self.h = 60, 40
        self.unit = 1
        self.t = 0
        self.state = "sit"
        self.hop_t = -1
        self.extra = None
        self.relx = 0
        self.facing_left = False

    def set_state(self, state, lo=0, hi=0):
        self.state = state
        self.state_until = self.t + random.randint(lo, hi)


def run(n, pet, hunt, cx, cy, walk_steering=False, left=0, max_rel=400):
    """N Ticks mit Zeiger auf (cx, cy); optional wie _tick in State walk die Steuerung fahren."""
    for _ in range(n):
        pet.t += 1
        hunt.step(pet, cx, cy)
        if pet.state == "walk" and walk_steering:
            target = hunt.target_relx(pet, left, max_rel)
            if abs(pet.relx - target) <= pet.unit:
                hunt.end(pet, pounce=True)
            else:
                pet.facing_left = target < pet.relx
            pet.relx += (-1 if pet.facing_left else 1) * pet.unit
            pet.relx = min(max(pet.relx, 0), max_rel)
            pet.x = left + pet.relx  # wie in _tick: Fenster folgt relx


random.seed(42)

# 1) Beobachten: sitzende Katze dreht sich zum nahen Zeiger
p, hu = FakePet(), MouseHunt()
run(3, p, hu, 500 + 60 + 30, 120)          # Zeiger rechts neben der Katze
assert p.facing_left is False, "rechts -> blickt nach rechts"
run(3, p, hu, 500 - 30, 120)                # Zeiger links
assert p.facing_left is True, "links -> blickt nach links"
print("1 Beobachten            ok")

# 2) Jagdstart: stiller Zeiger in Reichweite -> frueher oder spaeter walk + active
p, hu = FakePet(), MouseHunt()
run(HUNT_MAX, p, hu, 560, 115)
assert hu.active and p.state == "walk", f"Jagd gestartet (still={hu.still}, state={p.state})"
print("2 Jagdstart              ok")

# 3) Ziel erreichen: Katze laeuft zum Zeiger und pounce-huepft
p, hu = FakePet(), MouseHunt()
hu.active, hu.hunt_until = True, p.t + HUNT_MAX
p.state, p.x, p.relx = "walk", 300, 300      # konsistent: x = left + relx
run(200, p, hu, 400, 115, walk_steering=True)   # Ziel relx = 400-30 = 370
assert not hu.active and p.hop_t == 0 and p.state == "sit", f"angekommen (relx={p.relx})"
assert p.relx == 370, "Ziel unter dem Zeiger"
print("3 Ziel erreicht + Pounce ok")

# 4) Ausweichen: schnelle Maus direkt ueber der Katze
p, hu = FakePet(), MouseHunt()
p.x, p.y = 500, 100
run(1, p, hu, 600, 115)                       # erster Tick setzt nur den Merkposten
run(1, p, hu, 520, 110)                       # dann 80 px auf sie drauf = sehr schnell
assert p.hop_t == 0 and hu.cooldown == COOLDOWN, f"erschrocken (hop={p.hop_t}, cd={hu.cooldown})"
assert p.facing_left is False, "Maus links von Mitte 530 -> blickt nach rechts (von ihr weg)"
print("4 Ausweichen             ok")

# 5) Abbruch: Zeiger entfleucht -> Jagd endet ohne Pounce
p, hu = FakePet(), MouseHunt()
hu.active, hu.hunt_until = True, p.t + HUNT_MAX
p.state = "walk"
run(2, p, hu, 500 + 90 * 3 + 400, 115)     # weit weg (radius=90*unit, FAR=1.5)
assert not hu.active, "Jagd abgebrochen"
print("5 Abbruch bei Distanz    ok")

# 6) STILL-Schwelle: zu kurzes Stillhalten startet keine Jagd
p, hu = FakePet(), MouseHunt()
run(STILL - 5, p, hu, 560, 115)
assert hu.still == STILL - 5 and not hu.active
print("6 STILL-Schwelle         ok")

print("\nAlle Jagd-Tests bestanden.")
