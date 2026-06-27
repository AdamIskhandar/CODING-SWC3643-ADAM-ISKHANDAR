"""
game_manager.py – GameManager class: state machine, scoring, input, update, draw.
"""

import sys
import os
import math
import time
import random
import pygame

from constants import (
    SCREEN_W, SCREEN_H, FPS,
    C_BG, C_WHITE, C_GOLD, C_RED, C_GREEN, C_BLUE,
    C_PURPLE, C_DARK_PUR, C_GREY, C_DARK, C_PANEL2,
    LEFT_BANK_W, RIVER_X, RIVER_W, RIGHT_BANK_X, RIGHT_BANK_W,
    BOAT_CAPACITY,
    draw_text, draw_rounded_rect,
)
from entity import Entity
from boat import Boat
from puzzle_rules import PuzzleRules
from level import LEVELS

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets", "images")


def load_img(name, scale=None):
    path = os.path.join(ASSET_DIR, f"{name}.png")
    img  = pygame.image.load(path).convert_alpha()
    if scale:
        img = pygame.transform.scale(img, scale)
    return img


class GameManager:
    """Manages game state, screens, scoring, and overall flow."""

    STATE_MENU     = "menu"
    STATE_STORY    = "story"
    STATE_PLAYING  = "playing"
    STATE_PAUSED   = "paused"
    STATE_WIN      = "win"
    STATE_LOSE     = "lose"
    STATE_GAMEOVER = "gameover"
    STATE_INST     = "instructions"

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption("Fantasy Kingdom: The River of Trials")
        self.clock  = pygame.time.Clock()

        # Language
        self.lang   = "en"   # "en" | "my"

        # Fonts
        self.font_xl   = pygame.font.SysFont("georgia",    52, bold=True)
        self.font_lg   = pygame.font.SysFont("georgia",    34, bold=True)
        self.font_md   = pygame.font.SysFont("segoeui",    24)
        self.font_sm   = pygame.font.SysFont("segoeui",    18)
        self.font_mono = pygame.font.SysFont("couriernew", 20, bold=True)

        # Score
        self.total_score  = 0
        self.level_scores = []

        # Level tracking
        self.current_level_idx = 0

        # State
        self.state = self.STATE_MENU

        # Particle system
        self.particles = []

        # Button rects (populated during draw)
        self.btn_rects = {}

        # Load assets and setup level
        self.load_assets()
        self.setup_level(0)

        # Animations
        self.menu_phase   = 0.0
        self.win_phase    = 0.0
        self.shake_frames = 0
        self.shake_offset = (0, 0)

        # Move counter for score
        self.move_count = 0

        # Violation display
        self.violation_msg   = ""
        self.violation_timer = 0.0

    # ── ASSET LOADING ────────────────────────────────────────────
    def load_assets(self):
        self.images = {}
        keys = ["wizard", "dragon", "knight", "princess",
                "crystal", "potion", "spellbook", "boat",
                "left_bank", "right_bank", "river"]
        for k in keys:
            try:
                self.images[k] = load_img(k)
            except Exception as e:
                print(f"Warning: could not load {k}: {e}")

    # ── LEVEL SETUP ──────────────────────────────────────────────
    def setup_level(self, idx):
        self.current_level_idx = idx
        self.level = LEVELS[idx]

        # Build entities
        all_def = [
            ("Wizard",    "wizard",    "character",
             "The Wizard – steers the boat and keeps order.",
             "Ahli Sihir – mengemudi bot dan menjaga ketertiban."),
            ("Dragon",    "dragon",    "character",
             "The Dragon – powerful but dangerous.",
             "Naga – kuat tetapi berbahaya."),
            ("Knight",    "knight",    "character",
             "The Knight – brave but impulsive.",
             "Ksatria – berani tetapi gopoh."),
            ("Princess",  "princess",  "character",
             "The Princess – must be protected.",
             "Puteri – mesti dilindungi."),
            ("Crystal",   "crystal",   "item",
             "Magic Crystal – precious and fragile.",
             "Kristal Sihir – berharga dan rapuh."),
            ("Potion",    "potion",    "item",
             "Potion – magical brew, don't drink yet!",
             "Ramuan – jangan diminum dulu!"),
            ("SpellBook", "spellbook", "item",
             "Spell Book – ancient tome of magic.",
             "Buku Sihir – buku sihir purba."),
        ]

        self.entities = []
        for name, key, etype, desc_en, desc_my in all_def:
            if name in self.level.entity_names:
                e = Entity(name, key, etype, desc_en, desc_my)
                img = self.images.get(key)
                if img:
                    e.image = pygame.transform.scale(img, (72, 72))
                self.entities.append(e)

        # Boat
        self.boat = Boat()
        self.boat.image = self.images.get("boat")
        if self.boat.image:
            self.boat.image = pygame.transform.scale(self.boat.image, (160, 65))

        # Time
        self.time_left  = float(self.level.time_limit)
        self.move_count = 0
        self.selected   = None

        # Layout entities
        self.layout_bank("left")

    def layout_bank(self, side):
        """Arrange entities on a bank in a grid."""
        ents    = [e for e in self.entities if e.location == side]
        cols    = 2
        start_x = 30 if side == "left" else RIGHT_BANK_X + 18
        start_y = 190
        pad_x, pad_y = 88, 100

        for i, e in enumerate(ents):
            col = i % cols
            row = i // cols
            tx  = start_x + col * pad_x
            ty  = start_y + row * pad_y
            e.target_x = tx
            e.target_y = ty
            e.draw_x   = tx
            e.draw_y   = ty

    # ── PARTICLE SYSTEM ──────────────────────────────────────────
    def spawn_particles(self, x, y, color, n=12, speed=3):
        for _ in range(n):
            angle = random.uniform(0, math.pi * 2)
            spd   = random.uniform(1, speed)
            life  = random.uniform(0.4, 1.0)
            self.particles.append({
                "x": x, "y": y,
                "vx": math.cos(angle) * spd,
                "vy": math.sin(angle) * spd,
                "life": life, "max_life": life,
                "color": color, "size": random.randint(3, 7)
            })

    def update_particles(self, dt):
        for p in self.particles:
            p["x"]    += p["vx"]
            p["y"]    += p["vy"]
            p["vy"]   += 0.08
            p["life"] -= dt
        self.particles = [p for p in self.particles if p["life"] > 0]

    def draw_particles(self, surf):
        for p in self.particles:
            alpha = p["life"] / p["max_life"]
            size  = max(1, int(p["size"] * alpha))
            pygame.draw.circle(surf, p["color"],
                               (int(p["x"]), int(p["y"])), size)

    # ── MAIN LOOP ────────────────────────────────────────────────
    def run(self):
        running   = True
        last_time = time.time()

        while running:
            now = time.time()
            dt  = min(now - last_time, 0.05)
            last_time = now

            self.menu_phase += dt
            events = pygame.event.get()
            for ev in events:
                if ev.type == pygame.QUIT:
                    running = False
                    break
                self.handle_event(ev)

            self.update(dt)
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

    # ── EVENT HANDLING ───────────────────────────────────────────
    def handle_event(self, ev):
        if ev.type == pygame.KEYDOWN:
            self.handle_key(ev.key)
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.handle_click(ev.pos)
        elif ev.type == pygame.MOUSEMOTION:
            self.handle_hover(ev.pos)

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.state == self.STATE_PLAYING:
                self.state = self.STATE_PAUSED
            elif self.state == self.STATE_PAUSED:
                self.state = self.STATE_PLAYING
            elif self.state in (self.STATE_WIN, self.STATE_LOSE,
                                self.STATE_GAMEOVER, self.STATE_STORY,
                                self.STATE_INST):
                self.state = self.STATE_MENU

        elif key == pygame.K_r and self.state == self.STATE_PLAYING:
            self.restart_level()

        elif key == pygame.K_l and self.state == self.STATE_PLAYING:
            self.lang = "my" if self.lang == "en" else "en"

    def handle_hover(self, pos):
        if self.state != self.STATE_PLAYING:
            return
        for e in self.entities:
            e.hover = e.rect.collidepoint(pos)

    def handle_click(self, pos):
        # Button clicks (all states)
        for name, r in self.btn_rects.items():
            if r.collidepoint(pos):
                self.on_button(name)
                return

        # Gameplay clicks only
        if self.state != self.STATE_PLAYING:
            return

        # Clicked an entity?
        clicked_entity = None
        for e in self.entities:
            if e.rect.collidepoint(pos):
                clicked_entity = e
                break

        if clicked_entity:
            self.try_select(clicked_entity)
            return

        # Clicked on the boat to deselect?
        if self.boat.image:
            boat_rect = pygame.Rect(int(self.boat.x), int(self.boat.y), 160, 65)
            if boat_rect.collidepoint(pos):
                self.selected = None
                for e in self.entities:
                    e.selected = False

    def on_button(self, name):
        if name == "start":
            self.setup_level(0)
            self.state = self.STATE_STORY
        elif name == "instructions":
            self.state = self.STATE_INST
        elif name == "exit":
            pygame.quit()
            sys.exit()
        elif name == "inst_back":
            self.state = self.STATE_MENU
        elif name == "story_play":
            self.state = self.STATE_PLAYING
        elif name == "cross":
            self.try_cross()
        elif name == "remove":
            self.try_remove_from_boat()
        elif name == "pause_resume":
            self.state = self.STATE_PLAYING
        elif name == "pause_restart":
            self.restart_level()
        elif name == "pause_menu":
            self.state = self.STATE_MENU
        elif name == "pause_lang":
            self.lang = "my" if self.lang == "en" else "en"
        elif name == "win_next":
            if self.current_level_idx + 1 < len(LEVELS):
                self.setup_level(self.current_level_idx + 1)
                self.state = self.STATE_STORY
            else:
                self.state = self.STATE_GAMEOVER
        elif name == "win_menu":
            self.state = self.STATE_MENU
        elif name == "lose_retry":
            self.restart_level()
        elif name == "lose_menu":
            self.state = self.STATE_MENU
        elif name == "gameover_menu":
            self.total_score  = 0
            self.level_scores = []
            self.state = self.STATE_MENU
        elif name == "lang_toggle":
            self.lang = "my" if self.lang == "en" else "en"

    # ── GAMEPLAY LOGIC ───────────────────────────────────────────
    def try_select(self, entity):
        """Try to select / board an entity."""
        if self.boat.moving:
            return

        # If clicking already-selected entity → board/unboard
        if entity.selected:
            if entity.location == self.boat.side:
                self.try_board(entity)
            return

        # Deselect all first
        for e in self.entities:
            e.selected = False
        self.selected = None

        # Can we interact with this entity?
        if entity.location in ("left", "right"):
            if entity.location != self.boat.side:
                self.show_violation(
                    "Entity is on the other side!" if self.lang == "en"
                    else "Entiti berada di seberang lain!"
                )
                return
            entity.selected = True
            self.selected   = entity
        elif entity.location == "boat":
            entity.selected = True
            self.selected   = entity

    def try_board(self, entity):
        """Board a selected entity onto the boat."""
        if entity.location == "boat":
            self.unboard(entity)
            return

        # Boat capacity check
        if len(self.boat.passengers) >= BOAT_CAPACITY:
            self.show_violation(
                "Boat is full! (max 2)" if self.lang == "en"
                else "Bot penuh! (maks 2)"
            )
            return

        # A non-Wizard can only board if the Wizard is already on the boat.
        # The Wizard himself can always board (alone or as second passenger is
        # impossible since capacity is 2 and Wizard must be first).
        wizard_on_boat = any(e.name == "Wizard" and e.location == "boat"
                             for e in self.entities)
        if entity.name != "Wizard" and not wizard_on_boat:
            self.show_violation(
                "Wizard must board first!" if self.lang == "en"
                else "Ahli Sihir mesti naik bot dahulu!"
            )
            return

        # Board
        entity.location = "boat"
        self.boat.passengers.append(entity)
        entity.selected = False
        self.selected   = None

        # Update layout
        slots = self.boat.get_passenger_slots()
        for i, p in enumerate(self.boat.passengers):
            if i < len(slots):
                p.target_x = slots[i][0]
                p.target_y = slots[i][1]

        self.spawn_particles(int(entity.draw_x) + 36, int(entity.draw_y) + 36,
                             C_GOLD, n=8)

    def unboard(self, entity):
        """Remove entity from boat back to current bank."""
        entity.location = self.boat.side
        self.boat.passengers.remove(entity)
        entity.selected = False
        self.selected   = None
        self.layout_bank(self.boat.side)

    def try_remove_from_boat(self):
        """Remove selected entity from boat."""
        if self.selected and self.selected.location == "boat":
            self.unboard(self.selected)

    def try_cross(self):
        """Attempt to cross the river."""
        if self.boat.moving:
            return

        # Must have someone on the boat first
        if len(self.boat.passengers) == 0:
            self.show_violation(
                "No one to cross!" if self.lang == "en"
                else "Tiada siapa untuk menyeberang!"
            )
            return

        # Wizard must be the one steering
        wizard_aboard = any(e.name == "Wizard" for e in self.boat.passengers)
        if not wizard_aboard:
            self.show_violation(
                "The Wizard must steer the boat!" if self.lang == "en"
                else "Ahli Sihir mesti mengemudi bot!"
            )
            return

        departing_side = self.boat.side
        dest_side      = "right" if departing_side == "left" else "left"
        boarding_names = {e.name for e in self.boat.passengers}

        # Simulate the move: passengers are "in transit" (neither bank)
        for e in self.entities:
            if e.name in boarding_names:
                e._saved_loc = e.location
                e.location   = "__crossing__"

        # Validate the bank being LEFT behind
        ok_src, v_src = PuzzleRules.check_bank(self.entities, departing_side, self.lang)

        # Validate the bank being ARRIVED AT (passengers temporarily placed there)
        for e in self.entities:
            if hasattr(e, "_saved_loc"):
                e.location = dest_side          # pretend they've landed
        ok_dst, v_dst = PuzzleRules.check_bank(self.entities, dest_side, self.lang)

        # Restore real locations
        for e in self.entities:
            if hasattr(e, "_saved_loc"):
                e.location = e._saved_loc
                del e._saved_loc

        if not ok_src:
            self.show_violation(v_src[0])
            self.shake_frames = 20
            return

        if not ok_dst:
            self.show_violation(v_dst[0])
            self.shake_frames = 20
            return

        # All clear – sail!
        self.boat.start_crossing()
        self.move_count += 1
        self.spawn_particles(int(self.boat.x) + 80, int(self.boat.y) + 20,
                             C_BLUE, n=15, speed=4)

    def finish_crossing(self):
        """Called when boat arrives – land passengers."""
        dest = self.boat.side
        for e in self.boat.passengers:
            e.location = dest
        self.boat.passengers.clear()
        self.layout_bank(dest)

        # Safety-net validation (try_cross pre-validates, but check again to be safe)
        ok, violations = PuzzleRules.check_all(self.entities, self.lang)
        if not ok:
            self.show_violation(violations[0])
            self.shake_frames = 25
            # Do NOT check for win if the state is illegal
            return

        # Check win only when the landing state is fully valid
        if PuzzleRules.is_won(self.entities):
            self.compute_score()
            self.state     = self.STATE_WIN
            self.win_phase = 0.0
            self.spawn_particles(500, 300, C_GOLD, n=40, speed=6)

    def compute_score(self):
        time_bonus  = max(0, int(self.time_left * 2))
        move_bonus  = max(0, 500 - self.move_count * 20)
        level_score = 1000 + time_bonus + move_bonus
        self.level_scores.append(level_score)
        self.total_score += level_score

    def restart_level(self):
        self.setup_level(self.current_level_idx)
        self.state = self.STATE_PLAYING

    def show_violation(self, msg):
        self.violation_msg   = msg
        self.violation_timer = 3.0

    # ── UPDATE ───────────────────────────────────────────────────
    def update(self, dt):
        self.update_particles(dt)

        if self.state == self.STATE_PLAYING:
            self.time_left = max(0.0, self.time_left - dt)
            if self.time_left <= 0:
                self.state = self.STATE_LOSE

            if self.violation_timer > 0:
                self.violation_timer -= dt

            # Boat crossing completion check
            prev_moving = self.boat.moving
            self.boat.update(dt)
            if prev_moving and not self.boat.moving:
                self.finish_crossing()

            for e in self.entities:
                e.update(dt)

            if self.shake_frames > 0:
                self.shake_offset = (random.randint(-4, 4),
                                     random.randint(-3, 3))
                self.shake_frames -= 1
            else:
                self.shake_offset = (0, 0)

        elif self.state == self.STATE_WIN:
            self.win_phase += dt
            for e in self.entities:
                e.update(dt)

    # ── DRAW (dispatcher) ────────────────────────────────────────
    def draw(self):
        self.btn_rects.clear()

        if self.state == self.STATE_MENU:
            self.draw_menu()
        elif self.state == self.STATE_INST:
            self.draw_instructions()
        elif self.state == self.STATE_STORY:
            self.draw_story()
        elif self.state == self.STATE_PLAYING:
            self.draw_game()
        elif self.state == self.STATE_PAUSED:
            self.draw_game()
            self.draw_pause_overlay()
        elif self.state == self.STATE_WIN:
            self.draw_game()
            self.draw_win_overlay()
        elif self.state == self.STATE_LOSE:
            self.draw_game()
            self.draw_lose_overlay()
        elif self.state == self.STATE_GAMEOVER:
            self.draw_gameover()

    # ── MENU ─────────────────────────────────────────────────────
    def draw_menu(self):
        surf = self.screen
        surf.fill(C_BG)

        # Starfield
        rng = random.Random(42)
        for _ in range(150):
            sx    = rng.randint(0, SCREEN_W)
            sy    = rng.randint(0, SCREEN_H)
            r     = rng.randint(1, 2)
            alpha = int(128 + 127 * math.sin(self.menu_phase * 0.5 + sx * 0.01))
            pygame.draw.circle(surf, (alpha, alpha, alpha), (sx, sy), r)

        # Title glow
        glow = pygame.Surface((700, 120), pygame.SRCALPHA)
        glow.fill((130, 0, 200, 30))
        surf.blit(glow, (150, 70))

        # Title
        t = math.sin(self.menu_phase * 1.5) * 3
        draw_text(surf, "✦ FANTASY KINGDOM ✦",
                  self.font_xl, C_GOLD, SCREEN_W // 2, 110 + t)
        draw_text(surf, "The River of Trials",
                  self.font_lg, C_GREY, SCREEN_W // 2, 170 + t)
        draw_text(surf, "Sungai Dugaan" if self.lang == "my" else "",
                  self.font_md, (150, 150, 200), SCREEN_W // 2, 208)

        # Entity previews
        icons = ["wizard", "knight", "princess", "dragon", "crystal", "potion", "spellbook"]
        for i, key in enumerate(icons):
            img = self.images.get(key)
            if img:
                sz   = 64
                img2 = pygame.transform.scale(img, (sz, sz))
                bob  = math.sin(self.menu_phase * 1.2 + i * 0.8) * 6
                x    = 100 + i * 120
                y    = int(280 + bob)
                surf.blit(img2, (x, y))

        # Buttons
        btn_data = [
            ("start",        "▶  START GAME"    if self.lang == "en" else "▶  MULAKAN PERMAINAN", C_PURPLE),
            ("instructions", "📖  INSTRUCTIONS"  if self.lang == "en" else "📖  ARAHAN",           (0, 80, 150)),
            ("exit",         "✖  EXIT"           if self.lang == "en" else "✖  KELUAR",            (120, 20, 20)),
        ]
        for i, (name, label, col) in enumerate(btn_data):
            r = self.draw_button(surf, label, SCREEN_W // 2, 390 + i * 72, 260, 52, col)
            self.btn_rects[name] = r

        # Language toggle
        lang_label = "🌐 Bahasa Melayu" if self.lang == "en" else "🌐 English"
        r = self.draw_button(surf, lang_label, SCREEN_W - 110, SCREEN_H - 35, 160, 36, (40, 40, 80))
        self.btn_rects["lang_toggle"] = r

        draw_text(surf, "Press L in-game to toggle language | Tekan L dalam permainan",
                  self.font_sm, (100, 100, 150), SCREEN_W // 2, SCREEN_H - 18)

        if self.total_score:
            draw_text(surf, f"Total Score: {self.total_score}",
                      self.font_md, C_GOLD, SCREEN_W // 2, 570)

        self.draw_particles(surf)

    # ── INSTRUCTIONS ─────────────────────────────────────────────
    def draw_instructions(self):
        surf = self.screen
        surf.fill(C_DARK)

        draw_rounded_rect(surf, C_PANEL2, (40, 30, 920, 600), 20)
        draw_text(surf, "📖 HOW TO PLAY" if self.lang == "en" else "📖 CARA BERMAIN",
                  self.font_lg, C_GOLD, SCREEN_W // 2, 70)

        lines_en = [
            "GOAL: Transport all entities from LEFT bank to RIGHT bank.",
            "",
            "🧙 The WIZARD must steer the boat — he must always be on it.",
            "🚣 Boat capacity: 2 (Wizard + 1 companion).",
            "",
            "⚠️  RULES (entities left alone will cause trouble!):",
            "   • Dragon + Princess (no Wizard)         → Dragon attacks!",
            "   • Dragon + Crystal (no Wizard)          → Crystal destroyed!",
            "   • Dragon + Potion (no Wizard, no Knight)→ Potion stolen!",
            "   • Dragon + SpellBook (no Wizard)        → SpellBook lost!",
            "   ✅ Knight alone can guard the Potion from the Dragon!",
            "",
            "CONTROLS:",
            "   • Click entity to select, click again to board/unboard the boat.",
            "   • Click CROSS button to sail across.",
            "   • P / ESC = Pause  |  R = Restart  |  L = Language",
        ]
        lines_my = [
            "MATLAMAT: Hantar semua entiti dari tebing KIRI ke tebing KANAN.",
            "",
            "🧙 AHLI SIHIR mesti mengemudi bot — beliau mesti sentiasa ada di bot.",
            "🚣 Kapasiti bot: 2 (Ahli Sihir + 1 teman).",
            "",
            "⚠️  PERATURAN (entiti yang ditinggalkan akan menyebabkan masalah!):",
            "   • Naga + Puteri (tanpa Ahli Sihir)              → Naga menyerang!",
            "   • Naga + Kristal (tanpa Ahli Sihir)             → Kristal dimusnahkan!",
            "   • Naga + Ramuan (tanpa Ahli Sihir / Ksatria)    → Ramuan dicuri!",
            "   • Naga + Buku Sihir (tanpa Ahli Sihir)          → Buku Sihir hilang!",
            "   ✅ Ksatria sahaja boleh menjaga Ramuan daripada Naga!",
            "",
            "KAWALAN:",
            "   • Klik entiti untuk pilih, klik semula untuk naik/turun bot.",
            "   • Klik butang CROSS untuk belayar.",
            "   • P / ESC = Jeda  |  R = Mulakan Semula  |  L = Bahasa",
        ]
        lines = lines_my if self.lang == "my" else lines_en
        for i, line in enumerate(lines):
            col = (C_GOLD
                   if line.startswith(("GOAL", "MATLAMAT", "CONTROLS", "KAWALAN", "⚠️"))
                   else C_WHITE)
            draw_text(surf, line, self.font_sm, col, 80, 120 + i * 28,
                      anchor="midleft", shadow=False)

        r = self.draw_button(surf, "← BACK" if self.lang == "en" else "← KEMBALI",
                             SCREEN_W // 2, 620, 180, 48, (60, 0, 100))
        self.btn_rects["inst_back"] = r

    # ── STORY SCREEN ─────────────────────────────────────────────
    def draw_story(self):
        surf = self.screen
        surf.fill(C_BG)

        lvl   = LEVELS[self.current_level_idx]
        title = lvl.title_my if self.lang == "my" else lvl.title_en
        story = lvl.story_my if self.lang == "my" else lvl.story_en

        draw_rounded_rect(surf, (20, 15, 45, 240), (150, 100, 700, 430), 20)
        draw_text(surf, title, self.font_lg, C_GOLD, SCREEN_W // 2, 160)

        for i, line in enumerate(story.split("\n")):
            draw_text(surf, line, self.font_md, C_WHITE, SCREEN_W // 2, 240 + i * 34)

        # Entity preview for this level
        active = list(self.entities)
        for i, e in enumerate(active):
            img = self.images.get(e.image_key)
            if img:
                sz   = 56
                img2 = pygame.transform.scale(img, (sz, sz))
                x    = SCREEN_W // 2 - (len(active) - 1) * 34 + i * 68
                surf.blit(img2, (x - 28, 370))
                draw_text(surf, e.name, self.font_sm,
                          C_GOLD if e.name == "Wizard" else C_GREY,
                          x, 432, anchor="center", shadow=False)

        r = self.draw_button(surf,
                             "⚔ BEGIN QUEST!" if self.lang == "en" else "⚔ MULAKAN MISI!",
                             SCREEN_W // 2, 510, 220, 54, C_DARK_PUR)
        self.btn_rects["story_play"] = r
        draw_text(surf, "ESC = Menu", self.font_sm, (100, 100, 150), SCREEN_W - 60, SCREEN_H - 18)

    # ── MAIN GAME ────────────────────────────────────────────────
    def draw_game(self):
        surf    = self.screen
        ox, oy  = self.shake_offset

        # Backgrounds
        lb = self.images.get("left_bank")
        if lb:
            surf.blit(pygame.transform.scale(lb, (LEFT_BANK_W, SCREEN_H)), (ox, oy))

        rv = self.images.get("river")
        if rv:
            surf.blit(pygame.transform.scale(rv, (RIVER_W, SCREEN_H)), (RIVER_X + ox, oy))

        rb = self.images.get("right_bank")
        if rb:
            surf.blit(pygame.transform.scale(rb, (RIGHT_BANK_W, SCREEN_H)), (RIGHT_BANK_X + ox, oy))

        # Bank labels
        draw_text(surf, "🏰 CASTLE SIDE" if self.lang == "en" else "🏰 SISI ISTANA",
                  self.font_sm, C_GOLD, LEFT_BANK_W // 2, SCREEN_H - 22)
        draw_text(surf, "🐉 DRAGON'S LAIR" if self.lang == "en" else "🐉 SARANG NAGA",
                  self.font_sm, (220, 100, 100), RIGHT_BANK_X + RIGHT_BANK_W // 2, SCREEN_H - 22)

        # Boat
        self.boat.draw(surf)

        # Entities (bank first, then boat passengers on top)
        for e in self.entities:
            if e.location != "boat":
                e.draw(surf)
        for e in self.entities:
            if e.location == "boat":
                e.draw(surf)

        # Particles
        self.draw_particles(surf)

        # HUD
        self.draw_hud(surf)

        # Violation message
        if self.violation_timer > 0 and self.violation_msg:
            alpha = min(1.0, self.violation_timer / 0.5)
            col   = (int(255 * alpha), int(80 * alpha), int(80 * alpha))
            panel = pygame.Surface((720, 48), pygame.SRCALPHA)
            panel.fill((0, 0, 0, int(180 * alpha)))
            surf.blit(panel, (SCREEN_W // 2 - 360, SCREEN_H // 2 - 24))
            draw_text(surf, f"⚠ {self.violation_msg}", self.font_md,
                      col, SCREEN_W // 2, SCREEN_H // 2)

    def draw_hud(self, surf):
        # Top panel
        panel = pygame.Surface((SCREEN_W, 52), pygame.SRCALPHA)
        panel.fill((10, 5, 25, 200))
        surf.blit(panel, (0, 0))

        lvl   = self.level
        title = lvl.title_my if self.lang == "my" else lvl.title_en
        draw_text(surf, title, self.font_sm, C_GOLD, SCREEN_W // 2, 14, shadow=False)

        # Timer
        t = int(self.time_left)
        mins, secs = divmod(t, 60)
        timer_col  = (220, 50, 50) if self.time_left < 30 else C_WHITE
        draw_text(surf, f"⏱ {mins:02d}:{secs:02d}", self.font_mono,
                  timer_col, SCREEN_W // 2, 36)

        # Score / moves
        draw_text(surf, f"Score: {self.total_score}", self.font_sm, C_GOLD, 80, 14)
        moves_label = "Moves" if self.lang == "en" else "Langkah"
        draw_text(surf, f"{moves_label}: {self.move_count}", self.font_sm, C_GREY, 80, 36)

        # Boat side indicator
        side_label = (("Boat ◀ LEFT"  if self.lang == "en" else "Bot ◀ KIRI")
                      if self.boat.side == "left"
                      else ("Boat ▶ RIGHT" if self.lang == "en" else "Bot ▶ KANAN"))
        draw_text(surf, side_label, self.font_sm, C_BLUE, SCREEN_W - 110, 14)

        draw_text(surf, "L=Lang | R=Restart | ESC=Pause",
                  self.font_sm, (80, 80, 120), SCREEN_W - 160, 36)

        # Bottom HUD – action buttons
        by = SCREEN_H - 64
        r  = self.draw_button(surf,
                              "⛵ CROSS"   if self.lang == "en" else "⛵ SEBERANG",
                              RIVER_X + RIVER_W // 2, by, 150, 48, (0, 60, 140))
        self.btn_rects["cross"] = r

        if self.selected and self.selected.location == "boat":
            r2 = self.draw_button(surf,
                                  "◀ REMOVE" if self.lang == "en" else "◀ BUANG",
                                  RIVER_X + RIVER_W // 2 + 180, by, 140, 40, (100, 20, 20))
            self.btn_rects["remove"] = r2

        # Entity name tooltip
        for e in self.entities:
            if e.hover or e.selected:
                tip = e.desc_my if self.lang == "my" else e.desc_en
                draw_text(surf, tip, self.font_sm, C_GOLD,
                          SCREEN_W // 2, SCREEN_H - 84, shadow=True)
                break

        # Progress tally + bar
        right_count = sum(1 for e in self.entities if e.location == "right")
        total       = len(self.entities)
        prog_label  = (f"Crossed: {right_count}/{total}"
                       if self.lang == "en"
                       else f"Telah menyeberang: {right_count}/{total}")
        draw_text(surf, prog_label, self.font_sm, C_GREEN, RIGHT_BANK_X + 145, 60)

        bar_w = 240
        bar_x = RIGHT_BANK_X + 25
        bar_y = 72
        pygame.draw.rect(surf, (40, 40, 60), (bar_x, bar_y, bar_w, 12), border_radius=6)
        fill = int(bar_w * right_count / max(1, total))
        pygame.draw.rect(surf, C_GREEN, (bar_x, bar_y, fill, 12), border_radius=6)

    # ── OVERLAYS ─────────────────────────────────────────────────
    def draw_pause_overlay(self):
        surf = self.screen
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        surf.blit(overlay, (0, 0))
        draw_rounded_rect(surf, (20, 15, 45, 240), (350, 160, 300, 340), 20)

        draw_text(surf, "⏸ PAUSED" if self.lang == "en" else "⏸ DIJEDA",
                  self.font_lg, C_GOLD, SCREEN_W // 2, 210)

        btns = [
            ("pause_resume",  "▶ RESUME"   if self.lang == "en" else "▶ TERUSKAN",    C_PURPLE),
            ("pause_restart", "↺ RESTART"  if self.lang == "en" else "↺ MULA SEMULA", (80, 30, 0)),
            ("pause_lang",    "🌐 LANGUAGE" if self.lang == "en" else "🌐 BAHASA",     (0, 60, 100)),
            ("pause_menu",    "⌂ MENU"     if self.lang == "en" else "⌂ MENU",        (60, 20, 80)),
        ]
        for i, (name, label, col) in enumerate(btns):
            r = self.draw_button(surf, label, SCREEN_W // 2, 280 + i * 60, 200, 46, col)
            self.btn_rects[name] = r

    def draw_win_overlay(self):
        surf = self.screen
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        surf.blit(overlay, (0, 0))

        # Celebration particles
        for _ in range(3):
            self.spawn_particles(
                random.randint(100, 900), random.randint(100, 400),
                (random.randint(150, 255), random.randint(150, 255), 0),
                n=2, speed=5
            )
        self.draw_particles(surf)

        draw_rounded_rect(surf, (30, 20, 60, 230), (250, 130, 500, 400), 20,
                          border=3, border_color=C_GOLD)

        t = math.sin(self.win_phase * 3) * 4
        draw_text(surf, "✨ VICTORY! ✨" if self.lang == "en" else "✨ MENANG! ✨",
                  self.font_xl, C_GOLD, SCREEN_W // 2, 175 + t)

        lvl_sc = self.level_scores[-1] if self.level_scores else 0
        draw_text(surf, f"Level Score: {lvl_sc}",      self.font_lg, C_WHITE, SCREEN_W // 2, 250)
        draw_text(surf, f"Total Score: {self.total_score}", self.font_md, C_GOLD, SCREEN_W // 2, 290)
        draw_text(surf, f"Moves: {self.move_count}",   self.font_md, C_GREY, SCREEN_W // 2, 320)

        if self.current_level_idx + 1 < len(LEVELS):
            r = self.draw_button(surf,
                                 "▶ NEXT LEVEL" if self.lang == "en" else "▶ TAHAP SETERUSNYA",
                                 SCREEN_W // 2, 390, 220, 52, C_DARK_PUR)
            self.btn_rects["win_next"] = r
        else:
            draw_text(surf,
                      "🏆 ALL LEVELS COMPLETE!" if self.lang == "en" else "🏆 SEMUA TAHAP SELESAI!",
                      self.font_md, C_GOLD, SCREEN_W // 2, 390)

        r2 = self.draw_button(surf, "⌂ MENU" if self.lang == "en" else "⌂ MENU",
                              SCREEN_W // 2, 460, 160, 46, (60, 20, 80))
        self.btn_rects["win_menu"] = r2

    def draw_lose_overlay(self):
        surf = self.screen
        overlay = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        overlay.fill((60, 0, 0, 160))
        surf.blit(overlay, (0, 0))
        draw_rounded_rect(surf, (30, 10, 20, 230), (300, 180, 400, 300), 20,
                          border=2, border_color=C_RED)
        draw_text(surf, "⌛ TIME'S UP!" if self.lang == "en" else "⌛ MASA TAMAT!",
                  self.font_xl, C_RED, SCREEN_W // 2, 240)
        draw_text(surf, "The kingdom waits..." if self.lang == "en" else "Kerajaan menunggu...",
                  self.font_md, C_GREY, SCREEN_W // 2, 295)

        r  = self.draw_button(surf, "↺ RETRY" if self.lang == "en" else "↺ CUBA LAGI",
                              SCREEN_W // 2, 360, 180, 50, (120, 20, 20))
        r2 = self.draw_button(surf, "⌂ MENU"  if self.lang == "en" else "⌂ MENU",
                              SCREEN_W // 2, 420, 160, 46, (60, 20, 80))
        self.btn_rects["lose_retry"] = r
        self.btn_rects["lose_menu"]  = r2

    def draw_gameover(self):
        surf = self.screen
        surf.fill((10, 5, 20))

        draw_text(surf, "🏆 QUEST COMPLETE! 🏆" if self.lang == "en" else "🏆 MISI SELESAI! 🏆",
                  self.font_xl, C_GOLD, SCREEN_W // 2, 140)
        draw_text(surf, "All three levels cleared!" if self.lang == "en"
                  else "Semua tiga tahap diselesaikan!",
                  self.font_lg, C_WHITE, SCREEN_W // 2, 210)
        draw_text(surf, f"FINAL SCORE: {self.total_score}",
                  self.font_xl, C_GOLD, SCREEN_W // 2, 290)

        for i, sc in enumerate(self.level_scores):
            draw_text(surf, f"Level {i+1}: {sc} pts",
                      self.font_md, C_GREY, SCREEN_W // 2, 360 + i * 35)

        r = self.draw_button(surf,
                             "⌂ MAIN MENU" if self.lang == "en" else "⌂ MENU UTAMA",
                             SCREEN_W // 2, 520, 220, 54, C_DARK_PUR)
        self.btn_rects["gameover_menu"] = r

        self.draw_particles(surf)
        self.spawn_particles(SCREEN_W // 2, 300, C_GOLD, n=1, speed=4)

    # ── BUTTON HELPER ────────────────────────────────────────────
    def draw_button(self, surf, text, cx, cy, w, h, color):
        mouse = pygame.mouse.get_pos()
        rect  = pygame.Rect(cx - w // 2, cy - h // 2, w, h)
        hover = rect.collidepoint(mouse)

        base   = color
        bright = tuple(min(255, c + 50) for c in color)
        col    = bright if hover else base
        border = C_GOLD if hover else tuple(min(255, c + 80) for c in color)

        draw_rounded_rect(surf, col, rect, 10, 2, border)
        if hover:
            glow = pygame.Surface((w + 8, h + 8), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*C_GOLD[:3], 40), (0, 0, w + 8, h + 8), border_radius=12)
            surf.blit(glow, (rect.x - 4, rect.y - 4))

        draw_text(surf, text, self.font_sm, C_WHITE, cx, cy)
        return rect