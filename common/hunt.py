"""Maus-Jagd - die Katze bemerkt den Mauszeiger und reagiert auf ihn.

Drei Reaktionen (nur im Sitzen und Gehen, nie beim Schlafen/Ziehen/Reisen):
  * **Beobachten:** liegt der Zeiger in Reichweite, dreht sich die Katze zu ihm.
  * **Jagen:** bewegt er sich eine Weile kaum neben ihr, schleicht sie zu seiner
    Stelle und macht am Ziel einen kleinen Sprung.
  * **Ausweichen:** fährt die Maus schnell über sie hinweg, huepft sie erschrocken
    weg und schaut von der Maus weg.

Plattformunabhaengig: Tk liefert die Zeigerposition (winfo_pointerxy) im selben
Koordinatenraum wie die Fensterposition der Katze. Alle Zeiten in Ticks (50 ms).
"""
import math
import random

RADIUS = 90      # Interesse-Radius in Bewegungseinheiten (x self.unit ~ Körperbreite/40)
STILL = 30       # Ticks still neben der Katze, bis die Jagd losgehen kann (1,5 s)
START_CHANCE = 0.05   # pro Tick, damit der Start natürlich zögert
HUNT_MAX = 240   # eine Jagd dauert höchstens so lange (12 s)
FAR = 1.5        # Jagdende, wenn der Zeiger auf das Faktor-fache des Radius entfleucht
FAST = 14        # px pro Tick, ab dem die Maus "schnell" ist (≈ 280 px/s)
COOLDOWN = 160   # Ruhepause nach Jagd oder Ausweichen (8 s)


class MouseHunt:
    """Zustand der Jagd; wird einmal pro Tick von Pet._tick aus step() aufgerufen."""

    def __init__(self):
        self.active = False
        self.cx = self.cy = 0
        self.vel = 0
        self.near = False
        self.still = 0
        self.cooldown = 0
        self.hunt_until = 0
        self._prev = None

    def step(self, pet, cx, cy):
        """Ein Tick Beobachtung: Geschwindigkeit messen, ausweichen/jagen starten, Jagd beenden."""
        self.cx, self.cy = cx, cy
        self.vel = 0 if self._prev is None else max(abs(cx - self._prev[0]), abs(cy - self._prev[1]))
        self._prev = (cx, cy)
        if self.cooldown:
            self.cooldown -= 1

        ccx, ccy = pet.x + pet.w / 2, pet.y + pet.h / 2
        dist = math.hypot(cx - ccx, cy - ccy)
        radius = RADIUS * pet.unit
        self.near = dist < radius

        if not self.near:
            self.still = 0
        elif self.vel < 3:
            self.still += 1
        else:
            self.still = max(0, self.still - 2)  # unruhige Zeiger zählen nur halb

        if self.active and (pet.state not in ("sit", "walk") or dist > radius * FAR
                            or pet.t >= self.hunt_until):
            self.end(pet)
            return

        if pet.state not in ("sit", "walk") or pet.hop_t >= 0 or pet.extra:
            return

        # Ausweichen: schnelle Maus direkt über der Katze -> erschrocken huepfen
        if (self.cooldown == 0 and self.vel >= FAST
                and pet.x - 4 <= cx <= pet.x + pet.w + 4 and pet.y - 4 <= cy <= pet.y + pet.h + 4):
            pet.hop_t = 0
            pet.facing_left = cx > ccx  # von der Maus weg schauen
            pet.set_state("sit", 20, 50)
            self.cooldown = COOLDOWN
            self.still = 0
            return

        if self.active:
            return

        # Beobachten: im Sitzen zum Zeiger drehen (mit kleinem toten Bereich gegen Flackern)
        if pet.state == "sit" and self.near and abs(cx - ccx) > 12:
            pet.facing_left = cx < ccx

        # Jagen starten: Zeiger liegt lange still in Reichweite
        if (pet.state == "sit" and self.near and self.still >= STILL
                and self.cooldown == 0 and random.random() < START_CHANCE):
            self.active = True
            self.hunt_until = pet.t + HUNT_MAX
            pet.set_state("walk", 60, 240)
            self.still = 0

    def target_relx(self, pet, left, max_rel):
        """Ziel für die Jagd: Zeiger-x, auf die Lauffläche geklemmt, als relx."""
        return min(max(self.cx - pet.w // 2 - left, 0), max_rel)

    def end(self, pet, pounce=False):
        """Jagd beenden; pounce=True heißt: am Ziel angekommen und ein Freudensprung."""
        self.active = False
        self.cooldown = COOLDOWN
        self.still = 0
        if pounce:
            pet.hop_t = 0
        pet.set_state("sit", 30, 90)
