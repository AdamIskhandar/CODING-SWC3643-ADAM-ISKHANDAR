"""
constants.py – All game-wide constants and utility drawing helpers.
"""

import pygame

# ─────────────────────────────────────────────────────────────────
# SCREEN / TIMING
# ─────────────────────────────────────────────────────────────────
SCREEN_W, SCREEN_H = 1000, 680
FPS = 60

# ─────────────────────────────────────────────────────────────────
# COLOURS
# ─────────────────────────────────────────────────────────────────
C_BG        = (15, 10, 30)
C_WHITE     = (255, 255, 255)
C_GOLD      = (255, 215, 0)
C_GOLD_DIM  = (180, 140, 0)
C_RED       = (220, 50, 50)
C_GREEN     = (50, 200, 100)
C_BLUE      = (50, 130, 255)
C_PURPLE    = (130, 0, 200)
C_DARK_PUR  = (60, 0, 100)
C_GREY      = (160, 160, 175)
C_DARK      = (25, 20, 40)
C_RIVER     = (20, 80, 180)
C_SHADOW    = (0, 0, 0, 120)
C_PANEL     = (20, 15, 40, 210)
C_PANEL2    = (30, 20, 60, 230)

# ─────────────────────────────────────────────────────────────────
# LAYOUT
# ─────────────────────────────────────────────────────────────────
LEFT_BANK_X   = 0
LEFT_BANK_W   = 290
RIVER_X       = 290
RIVER_W       = 420
RIGHT_BANK_X  = 710
RIGHT_BANK_W  = 290
BANK_Y        = 140
ENTITY_AREA_H = 420

# ─────────────────────────────────────────────────────────────────
# BOAT
# ─────────────────────────────────────────────────────────────────
BOAT_LEFT_X   = 320
BOAT_RIGHT_X  = 560
BOAT_Y        = 400
BOAT_W        = 160
BOAT_H        = 65
BOAT_CAPACITY = 2   # wizard + 1 other max


# ─────────────────────────────────────────────────────────────────
# UTILITY HELPERS
# ─────────────────────────────────────────────────────────────────
def lerp(a, b, t):
    return a + (b - a) * t


def draw_text(surf, text, font, color, cx, cy, anchor="center", shadow=True):
    if shadow:
        ts = font.render(text, True, (0, 0, 0))
        tr = ts.get_rect()
        setattr(tr, anchor, (cx + 2, cy + 2))
        surf.blit(ts, tr)
    t = font.render(text, True, color)
    r = t.get_rect()
    setattr(r, anchor, (cx, cy))
    surf.blit(t, r)
    return r


def draw_rounded_rect(surf, color, rect, radius=12, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)
