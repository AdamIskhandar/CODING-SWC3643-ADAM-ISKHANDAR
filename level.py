"""
level.py – Level class definition and all level data.
"""


class Level:
    """Defines a single puzzle level."""

    def __init__(self, number, time_limit, entity_names,
                 title_en, title_my, story_en, story_my):
        self.number       = number
        self.time_limit   = time_limit    # seconds
        self.entity_names = entity_names  # which entities are active
        self.title_en     = title_en
        self.title_my     = title_my
        self.story_en     = story_en
        self.story_my     = story_my


# ─────────────────────────────────────────────────────────────────
# ALL LEVELS
# ─────────────────────────────────────────────────────────────────
LEVELS = [
    Level(
        number=1,
        time_limit=240,
        entity_names=["Wizard", "Dragon", "Princess", "Crystal"],
        title_en="Level 1 – The Dragon's Hoard",
        title_my="Tahap 1 – Harta Naga",
        story_en=(
            "The Wizard must bring the Princess and the Magic Crystal\n"
            "across to the Dragon's lair. But the Dragon will attack\n"
            "them if the Wizard isn't present!"
        ),
        story_my=(
            "Ahli Sihir mesti membawa Puteri dan Kristal Sihir\n"
            "ke sarang Naga. Tetapi Naga akan menyerang\n"
            "jika Ahli Sihir tidak ada!"
        ),
    ),
    Level(
        number=2,
        time_limit=300,
        entity_names=["Wizard", "Dragon", "Princess", "Crystal", "Knight", "Potion"],
        title_en="Level 2 – The Quest Grows",
        title_my="Tahap 2 – Misi Semakin Mencabar",
        story_en=(
            "The Knight and a magical Potion join the quest.\n"
            "The Dragon will attack the Princess or destroy the Crystal\n"
            "without the Wizard. The loyal Knight can guard both the\n"
            "Princess and the Potion from the Dragon — even without the Wizard!"
        ),
        story_my=(
            "Ksatria dan Ramuan sihir turut serta dalam misi.\n"
            "Naga akan menyerang Puteri atau memusnahkan Kristal\n"
            "tanpa Ahli Sihir. Ksatria yang setia boleh melindungi\n"
            "Puteri dan Ramuan daripada Naga — walaupun tanpa Ahli Sihir!"
        ),
    ),
    Level(
        number=3,
        time_limit=360,
        entity_names=["Wizard", "Dragon", "Princess", "Crystal",
                      "Knight", "Potion", "SpellBook"],
        title_en="Level 3 – All or Nothing",
        title_my="Tahap 3 – Semua atau Tiada",
        story_en=(
            "All seven must cross! The Princess will drop the SpellBook\n"
            "if left near the Dragon without the Wizard. The brave Knight\n"
            "can now also shield the Princess from the Dragon — use him\n"
            "wisely. The ultimate challenge awaits!"
        ),
        story_my=(
            "Semua tujuh mesti menyeberang! Puteri akan menjatuhkan\n"
            "Buku Sihir jika bersama Naga tanpa Ahli Sihir. Ksatria\n"
            "yang berani kini boleh melindungi Puteri daripada Naga —\n"
            "gunakan dia dengan bijak. Cabaran tertinggi menanti!"
        ),
    ),
]