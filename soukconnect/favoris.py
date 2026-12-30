"""Liste de favoris d'un client (US-34)."""

from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.produit import Produit

TAILLE_MAXIMALE = 50


class ListeFavorisPleine(ErreurSoukConnect):
    """La liste a atteint sa taille maximale."""


class ListeFavoris:
    def __init__(self) -> None:
        self._produits: dict[str, Produit] = {}  # un dict conserve l'ordre d'insertion

    def ajouter(self, produit: Produit) -> bool:
        """Renvoie False si le produit était déjà en favori."""
        if produit in self:
            return False
        if len(self._produits) >= TAILLE_MAXIMALE:
            raise ListeFavorisPleine(f"Pas plus de {TAILLE_MAXIMALE} favoris")
        self._produits[produit.sku] = produit
        return True

    def retirer(self, produit: Produit) -> None:
        """Sans effet si le produit n'est pas en favori."""
        self._produits.pop(produit.sku, None)

    def produits(self) -> list[Produit]:
        return list(self._produits.values())

    def __contains__(self, produit: Produit) -> bool:
        return produit.sku in self._produits
