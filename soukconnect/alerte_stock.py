"""Alerte de stock bas (US-32) : un abonné du bus d'événements (pattern Observer)."""

from dataclasses import dataclass

from soukconnect.commande import Commande
from soukconnect.produit import ProduitEnStock


@dataclass(frozen=True)
class Alerte:
    cooperative: str
    sku: str
    stock_restant: int


class AlerteStock:
    """À abonner à « commande_payee ». Alerte à chaque commande tant que le stock reste bas."""

    def __init__(self, seuil: int = 5):
        self._seuil = seuil
        self.alertes: list[Alerte] = []

    def sur_commande_payee(self, commande: Commande) -> None:
        for ligne in commande.lignes:
            produit = ligne.produit
            # Seuls les produits stockés ont un stock ; sans coopérative, personne à prévenir
            if not isinstance(produit, ProduitEnStock) or produit.cooperative is None:
                continue
            if produit.stock < self._seuil:
                self.alertes.append(Alerte(produit.cooperative.nom, produit.sku, produit.stock))
