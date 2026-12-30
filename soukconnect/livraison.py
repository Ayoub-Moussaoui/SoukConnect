"""Politiques de frais de livraison (US-36) : pattern Strategy, comme les remises."""

from __future__ import annotations

from decimal import Decimal
from typing import Protocol

from soukconnect.client import Client
from soukconnect.outils import sans_accents

SEUIL_LIVRAISON_GRATUITE = Decimal("500")
FRAIS_LIVRAISON = Decimal("35")
FRAIS_VILLE_PARTENAIRE = Decimal("25")
VILLES_PARTENAIRES = frozenset({"casablanca", "rabat"})  # villes avec un entrepôt


class Livrable(Protocol):
    """Ce qu'il faut savoir pour calculer les frais : un panier et une commande conviennent."""

    @property
    def client(self) -> Client: ...

    def sous_total(self) -> Decimal: ...

    def poids_kg(self) -> Decimal: ...


class PolitiqueLivraison(Protocol):
    def frais(self, achat: Livrable) -> Decimal:
        """Frais de livraison du panier ou de la commande, en dirhams."""
        ...


class LivraisonStandard:
    def frais(self, achat: Livrable) -> Decimal:
        if achat.poids_kg() == 0:  # uniquement des produits numériques : rien à expédier
            return Decimal("0")
        if achat.sous_total() > SEUIL_LIVRAISON_GRATUITE:
            return Decimal("0")
        return self._tarif(achat)

    def _tarif(self, achat: Livrable) -> Decimal:
        return FRAIS_LIVRAISON


class LivraisonParVille(LivraisonStandard):
    """Tarif réduit dans les villes partenaires ; la gratuité reste prioritaire."""

    def _tarif(self, achat: Livrable) -> Decimal:
        ville = sans_accents(achat.client.ville).lower()
        if ville in VILLES_PARTENAIRES:
            return FRAIS_VILLE_PARTENAIRE
        return super()._tarif(achat)
