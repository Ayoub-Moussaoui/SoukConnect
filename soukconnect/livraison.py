"""Politiques de frais de livraison (US-36) : pattern Strategy, comme les remises."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Protocol

from soukconnect.outils import sans_accents

if TYPE_CHECKING:  # évite un import circulaire : commande.py importe livraison.py
    from soukconnect.commande import Commande

SEUIL_LIVRAISON_GRATUITE = Decimal("500")
FRAIS_LIVRAISON = Decimal("35")
FRAIS_VILLE_PARTENAIRE = Decimal("25")
VILLES_PARTENAIRES = frozenset({"casablanca", "rabat"})  # villes avec un entrepôt


class PolitiqueLivraison(Protocol):
    def frais(self, commande: Commande) -> Decimal:
        """Frais de livraison de la commande, en dirhams."""
        ...


class LivraisonStandard:
    def frais(self, commande: Commande) -> Decimal:
        if commande.poids_kg() == 0:  # uniquement des produits numériques : rien à expédier
            return Decimal("0")
        if commande.sous_total() > SEUIL_LIVRAISON_GRATUITE:
            return Decimal("0")
        return self._tarif(commande)

    def _tarif(self, commande: Commande) -> Decimal:
        return FRAIS_LIVRAISON


class LivraisonParVille(LivraisonStandard):
    """Tarif réduit dans les villes partenaires ; la gratuité reste prioritaire."""

    def _tarif(self, commande: Commande) -> Decimal:
        ville = sans_accents(commande.client.ville).lower()
        if ville in VILLES_PARTENAIRES:
            return FRAIS_VILLE_PARTENAIRE
        return super()._tarif(commande)
