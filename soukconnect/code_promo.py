"""Codes promo : un pourcentage de remise sur le sous-total."""

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.outils import arrondir

MOTIF_CODE = re.compile(r"[A-Z0-9]{3,20}")
POURCENTAGE_MAXIMUM = 50


@dataclass(frozen=True)
class CodePromo:
    code: str
    pourcentage: int

    def __post_init__(self) -> None:
        # dataclass figée : object.__setattr__ est le seul moyen de normaliser le champ
        object.__setattr__(self, "code", self.code.strip().upper())
        if not MOTIF_CODE.fullmatch(self.code):
            raise ValueError(f"Code promo mal formé : {self.code!r}")
        if not 1 <= self.pourcentage <= POURCENTAGE_MAXIMUM:
            raise ValueError(f"Le pourcentage va de 1 à {POURCENTAGE_MAXIMUM}")

    def remise(self, sous_total: Decimal, aujourd_hui: date) -> Decimal:
        return arrondir(sous_total * self.pourcentage / 100)
