"""
puzzle_rules.py – Stateless rules engine for the river-crossing puzzle.
"""


class PuzzleRules:
    """
    FANTASY KINGDOM PUZZLE RULES
    ─────────────────────────────
    Entities: Wizard, Knight, Princess, Dragon, Crystal, Potion, SpellBook

    Constraints:
    1. Dragon eats the Princess if Wizard is absent.
    2. Dragon destroys the Crystal if Wizard is absent.
    3. Dragon steals the Potion unless Wizard OR Knight is present.
       (Knight is loyal and will guard the Potion from the Dragon.)
    4. Princess loses the SpellBook if left near Dragon without Wizard.
    5. The boat needs the Wizard to operate (he steers).
    6. Boat holds maximum 2 entities (Wizard + 1).

    Rule schema
    ───────────
    Each rule has:
      predator  – the dangerous entity
      prey      – the entity at risk
      guardians – LIST of names; violation fires only when NONE of them are present.
                  (Having ANY one guardian on the same bank keeps the prey safe.)
    """

    RULES = [
        {
            # Knight is brave enough to protect the Princess from the Dragon
            # (same loyalty he shows when guarding the Potion).
            # Without this, Level 3 has no solution: after shuttling SpellBook
            # right and returning Dragon to the left bank, the Wizard must cross
            # Crystal — leaving Dragon + Princess alone, an inescapable deadlock.
            "en":       "Dragon eats Princess without Wizard or Knight!",
            "my":       "Naga memakan Puteri tanpa Ahli Sihir atau Ksatria!",
            "predator": "Dragon",
            "prey":     "Princess",
            "guardians": ["Wizard", "Knight"],
        },
        {
            "en":       "Dragon destroys Crystal without Wizard!",
            "my":       "Naga memusnahkan Kristal tanpa Ahli Sihir!",
            "predator": "Dragon",
            "prey":     "Crystal",
            "guardians": ["Wizard"],
        },
        {
            # Knight can guard the Potion from Dragon even without the Wizard.
            "en":       "Dragon steals the Potion — needs Wizard or Knight to guard it!",
            "my":       "Naga mencuri Ramuan — Ahli Sihir atau Ksatria perlu menjaganya!",
            "predator": "Dragon",
            "prey":     "Potion",
            "guardians": ["Wizard", "Knight"],
        },
        {
            "en":       "Princess drops SpellBook into river near Dragon!",
            "my":       "Puteri menjatuhkan Buku Sihir ke sungai berhampiran Naga!",
            "predator": "Dragon",
            "prey":     "SpellBook",
            "guardians": ["Wizard"],
        },
    ]

    @staticmethod
    def check_bank(entities, side, lang="en"):
        """Check if a given bank state is valid. Returns (ok, [violations])."""
        on_bank    = [e for e in entities if e.location == side]
        names      = {e.name for e in on_bank}
        violations = []

        for rule in PuzzleRules.RULES:
            pred     = rule["predator"]
            prey     = rule["prey"]
            guardians = rule["guardians"]
            # Violation fires when predator and prey are present but
            # NOT A SINGLE guardian is on the same bank.
            if pred in names and prey in names:
                if not any(g in names for g in guardians):
                    violations.append(rule["en"] if lang == "en" else rule["my"])

        return len(violations) == 0, violations

    @staticmethod
    def check_all(entities, lang="en"):
        ok_l, v_l = PuzzleRules.check_bank(entities, "left",  lang)
        ok_r, v_r = PuzzleRules.check_bank(entities, "right", lang)
        return ok_l and ok_r, v_l + v_r

    @staticmethod
    def is_won(entities):
        return all(e.location == "right" for e in entities)