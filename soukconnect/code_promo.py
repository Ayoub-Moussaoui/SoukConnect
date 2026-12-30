"""Codes promo : un pourcentage de remise sur le sous-total."""

import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.outils import arrondir, formater_prix

MOTIF_CODE = re.compile(r"[A-Z0-9]{3,20}")
POURCENTAGE_MAXIMUM = 50


class CodePromoInvalide(ErreurSoukConnect):
    """Le code existe mais ne s'applique pas à cet achat."""


@dataclass(frozen=True)
class CodePromo:
    code: str
    pourcentage: int
    expire_le: date | None = None  # dernier jour de validité, compris
    montant_minimum: Decimal = Decimal("0")

    def __post_init__(self) -> None:
        # dataclass figée : object.__setattr__ est le seul moyen de normaliser le champ
        object.__setattr__(self, "code", self.code.strip().upper())
        if not MOTIF_CODE.fullmatch(self.code):
            raise ValueError(f"Code promo mal formé : {self.code!r}")
        if not 1 <= self.pourcentage <= POURCENTAGE_MAXIMUM:
            raise ValueError(f"Le pourcentage va de 1 à {POURCENTAGE_MAXIMUM}")

    def remise(self, sous_total: Decimal, aujourd_hui: date) -> Decimal:
        if self.expire_le is not None and aujourd_hui > self.expire_le:
            raise CodePromoInvalide(f"Le code {self.code} est expiré")
        if sous_total < self.montant_minimum:
            raise CodePromoInvalide(
                f"Le code {self.code} exige un minimum de {formater_prix(self.montant_minimum)}"
            )
        return arrondir(sous_total * self.pourcentage / 100)


class RemiseCodePromo:
    """Adaptateur : présente un code promo comme une PolitiqueRemise (Strategy, TP3)."""

    def __init__(self, code: CodePromo, aujourd_hui: date):
        self._code = code
        self._aujourd_hui = aujourd_hui

    def appliquer(self, montant: Decimal) -> Decimal:
        return montant - self._code.remise(montant, self._aujourd_hui)
