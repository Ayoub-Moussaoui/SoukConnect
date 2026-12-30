"""Recherche par mots-clés (US-33) : un index inversé, mot → ensemble de SKU."""

from __future__ import annotations

from collections import defaultdict

from soukconnect.outils import mots_normalises, sans_accents
from soukconnect.produit import Produit

MOTS_IGNORES = frozenset(
    {"a", "au", "aux", "d", "de", "des", "du", "en", "et", "l", "la", "le", "les"}
)


def _mots_utiles(texte: str) -> set[str]:
    return set(mots_normalises(texte)) - MOTS_IGNORES


class IndexTexte:
    def __init__(self) -> None:
        self._produits: dict[str, Produit] = {}
        self._skus_par_mot: defaultdict[str, set[str]] = defaultdict(set)

    def indexer(self, produit: Produit) -> None:
        self._produits[produit.sku] = produit
        for mot in _mots_utiles(produit.nom):
            self._skus_par_mot[mot].add(produit.sku)

    def rechercher(self, requete: str) -> list[Produit]:
        """Produits dont le nom contient TOUS les mots de la requête, triés par nom."""
        mots = _mots_utiles(requete)
        if not mots:
            return []
        skus = set.intersection(*(self._skus_par_mot.get(mot, set()) for mot in mots))
        trouves = [self._produits[sku] for sku in skus]
        return sorted(trouves, key=lambda p: (sans_accents(p.nom).lower(), p.sku))
