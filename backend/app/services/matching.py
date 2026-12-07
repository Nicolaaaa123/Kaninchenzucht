"""Ordnet eine gelesene Chip-/Tätowierung-Nummer einem Tier zu.

Wird sowohl vom Bewertungskarten-Scan als auch vom Chip-Scanner genutzt.
Verglichen wird ohne Leerzeichen und Trennzeichen ("480 434" = "480434"):

1. exakte Übereinstimmung,
2. nur die letzten Stellen gelesen/getippt (Karten, manche Leser),
3. umgekehrt: der Leser liefert den langen Chip-Code (z.B. 15 Stellen) und
   gespeichert ist nur die kurze Nummer an dessen Ende.

Eindeutig => automatisch zugeordnet, mehrdeutig => als Auswahl-Kandidaten
zurückgegeben statt geraten.
"""

import re
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models

MIN_SUFFIX_LENGTH = 3
# Für Fall 3: ab dieser Länge gilt die gelesene Nummer als "langer Chip-Code",
# und gespeicherte Nummern müssen mindestens so lang sein, um Zufallstreffer zu vermeiden
MIN_FULL_CODE_LENGTH = 9
MIN_STORED_LENGTH = 5


def _normalize(value: str | None) -> str:
    return re.sub(r"[^0-9A-Z]", "", (value or "").upper())


def match_animal_by_identifier(
    db: Session, identifier: str | None, tenant_id: uuid.UUID
) -> tuple[models.Animal | None, list[models.Animal]]:
    needle = _normalize(identifier)
    if not needle:
        return None, []

    animals = db.execute(select(models.Animal).where(models.Animal.tenant_id == tenant_id)).scalars().all()
    numbers = [(a, [n for n in (_normalize(a.chip_number), _normalize(a.tattoo_number)) if n]) for a in animals]

    exact = [a for a, own in numbers if needle in own]
    if len(exact) == 1:
        return exact[0], []
    if len(exact) > 1:
        return None, exact

    if len(needle) < MIN_SUFFIX_LENGTH:
        return None, []

    matches = [a for a, own in numbers if any(n.endswith(needle) for n in own)]
    if not matches and len(needle) >= MIN_FULL_CODE_LENGTH:
        matches = [
            a for a, own in numbers if any(len(n) >= MIN_STORED_LENGTH and needle.endswith(n) for n in own)
        ]
    if len(matches) == 1:
        return matches[0], []
    return None, matches
