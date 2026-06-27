"""
entity.py – The Entity class representing any movable character or item.
"""

import math
import pygame
from constants import C_GOLD, lerp


class Entity:
    """Represents any movable character or item in the puzzle."""

    def __init__(self, name, image_key, entity_type, desc_en, desc_my,
                 eats=None, eaten_by=None, guards=None):
        self.name       = name           # display name
        self.image_key  = image_key      # asset file key
        self.type       = entity_type    # "character" | "item"
        self.desc_en    = desc_en        # English description
        self.desc_my    = desc_my        # Malay description
        self.eats       = eats or []     # names this entity will harm
        self.eaten_by   = eaten_by or [] # names that harm this entity
        self.guards     = guards or []   # names this entity protects

        # Position state
        self.location   = "left"         # "left" | "boat" | "right"
        self.selected   = False
        self.on_boat    = False

        # Visual
        self.image      = None           # loaded in Game.load_assets()
        self.rect       = pygame.Rect(0, 0, 72, 72)
        self.draw_x     = 0.0
        self.draw_y     = 0.0
        self.target_x   = 0.0
        self.target_y   = 0.0
        self.anim_speed = 0.15
        self.hover      = False
        self.bob_offset = 0.0
        self.bob_phase  = 0.0

    def update(self, dt):
        self.draw_x = lerp(self.draw_x, self.target_x, self.anim_speed)
        self.draw_y = lerp(self.draw_y, self.target_y, self.anim_speed)
        self.bob_phase += dt * 1.8
        self.bob_offset = math.sin(self.bob_phase) * (4 if self.selected else 2)

    def draw(self, surf):
        x = int(self.draw_x)
        y = int(self.draw_y + self.bob_offset)

        # Shadow
        shadow_surf = pygame.Surface((70, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), (0, 0, 70, 18))
        surf.blit(shadow_surf, (x + 1, y + 68))

        # Glow if selected
        if self.selected:
            glow = pygame.Surface((84, 84), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (255, 215, 0, 60), (0, 0, 84, 84))
            surf.blit(glow, (x - 6, y - 6))

        # Hover highlight
        if self.hover and not self.selected:
            glow2 = pygame.Surface((80, 80), pygame.SRCALPHA)
            pygame.draw.ellipse(glow2, (200, 200, 255, 40), (0, 0, 80, 80))
            surf.blit(glow2, (x - 4, y - 4))

        # Sprite
        if self.image:
            surf.blit(self.image, (x, y))

        # Selection ring
        if self.selected:
            pygame.draw.circle(surf, C_GOLD, (x + 36, y + 36), 40, 3)

        self.rect.topleft = (x, y)
