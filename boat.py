"""
boat.py – The Boat class that ferries entities across the river.
"""

import math
from constants import BOAT_LEFT_X, BOAT_RIGHT_X, BOAT_Y


class Boat:
    """The magical boat that ferries entities across the river."""

    def __init__(self):
        self.side       = "left"   # "left" | "right"
        self.passengers = []       # list of Entity objects
        self.image      = None

        self.x          = float(BOAT_LEFT_X)
        self.y          = float(BOAT_Y)
        self.target_x   = float(BOAT_LEFT_X)
        self.moving     = False
        self.speed      = 3.0
        self.bob_phase  = 0.0
        self.bob_y      = 0.0

    def get_passenger_slots(self):
        """Return (x, y) pixel positions for passengers on the boat."""
        if len(self.passengers) == 0:
            return []
        elif len(self.passengers) == 1:
            return [(int(self.x) + 45, int(self.y) - 55)]
        else:
            return [(int(self.x) + 20, int(self.y) - 55),
                    (int(self.x) + 85, int(self.y) - 55)]

    def start_crossing(self):
        if self.side == "left":
            self.target_x = float(BOAT_RIGHT_X)
        else:
            self.target_x = float(BOAT_LEFT_X)
        self.moving = True

    def update(self, dt):
        self.bob_phase += dt * 1.2
        self.bob_y = math.sin(self.bob_phase) * 4

        if self.moving:
            dx = self.target_x - self.x
            if abs(dx) < 2:
                self.x = self.target_x
                self.moving = False
                self.side = "right" if self.side == "left" else "left"
            else:
                self.x += dx * 0.04

        # Update passenger positions
        slots = self.get_passenger_slots()
        for i, p in enumerate(self.passengers):
            if i < len(slots):
                p.target_x = slots[i][0]
                p.target_y = slots[i][1] + self.bob_y

    def draw(self, surf):
        y = int(self.y + self.bob_y)
        if self.image:
            surf.blit(self.image, (int(self.x), y))
