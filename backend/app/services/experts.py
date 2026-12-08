"""Schweizer Kaninchen-Experten (Preisrichter) für die Erkennung beim Karten-Scan.

Entspricht frontend/src/data/experts.ts (Expertenliste Stand März 2026) -- bei
Änderungen beide Stellen anpassen."""

import re

OFFICIAL_EXPERTS = [
    "Armin Ackermann", "Marcel Affolter", "Marc Bärtschi", "Flavien Beuchat", "Klaus Blättler",
    "Daniel Bodenmann", "Lars Bösch", "Michael Braun", "Beat Brudermann", "Philipp Bucher",
    "Markus Durrer", "Marco Eberle", "Marc Eggen", "Jean-Claude Eicher", "Markus Eyholzer",
    "Bruno Ferreira", "Simon Foser", "Monika Furrer", "Michel Gruaz", "Jana Hamann", "Urban Hamann",
    "Fabian Herren", "Sandra Heuberger", "Franz Käser", "Roland Lüthi", "Walter Mäder",
    "Jean-Luc Maillard", "Jean-Louis Meyer", "Luc Page", "Markus Pfiffner", "Stefan Röthlisberger",
    "Beat Schweizer", "Mirko Solari", "Martin Urech",
]


def _normalize(value: str) -> str:
    s = value.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("é", "e"), ("è", "e")):
        s = s.replace(a, b)
    # Mittelinitiale ("Martin T. Urech") und Satzzeichen ignorieren
    s = re.sub(r"\b[a-z]\.", " ", s)
    s = re.sub(r"[.,]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _lookup() -> dict[str, str]:
    table: dict[str, str] = {}
    for name in OFFICIAL_EXPERTS:
        first, _, last = name.partition(" ")
        table[_normalize(name)] = name
        table[_normalize(f"{last} {first}")] = name
    return table


_TABLE = _lookup()


def canonical_expert_names(raw: str | None) -> str | None:
    """Vereinheitlicht den auf der Karte gelesenen Text auf die Schreibweise der
    Expertenliste. Unbekannte Namen bleiben wie gelesen; zwei Experten mit " / "."""
    result: list[str] = []
    for part in re.split(r"\s*(?:/|&|\+|;| und )\s*", raw or ""):
        part = part.strip()
        if not part:
            continue
        text = _normalize(part)
        # Name kann von Adresse gefolgt sein oder Doppelnamen haben ("Heuberger-Ursprung")
        match = next(
            (full for key, full in _TABLE.items() if text == key or text.startswith((key + " ", key + "-"))),
            None,
        )
        name = match or part
        if name not in result:
            result.append(name)
    return " / ".join(result) or None
