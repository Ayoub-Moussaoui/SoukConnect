"""Dépôts (pattern Repository) : ranger et retrouver paniers et commandes.

Ici en mémoire ; une version PostgreSQL offrirait les mêmes méthodes (architecture hexagonale).
"""

from __future__ import annotations

import uuid

from soukconnect.actions_panier import Historique
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.panier import Panier


class RessourceIntrouvable(ErreurSoukConnect):
    """Aucun panier ou aucune commande ne porte cet identifiant."""


class DepotPaniers:
    def __init__(self) -> None:
        self._paniers: dict[str, Panier] = {}
        self._historiques: dict[str, Historique] = {}

    def creer(self, client: Client) -> tuple[str, Panier]:
        # Identifiant aléatoire : impossible de deviner le panier d'un autre client
        identifiant = uuid.uuid4().hex
        panier = Panier(client)
        self._paniers[identifiant] = panier
        self._historiques[identifiant] = Historique()
        return identifiant, panier

    def obtenir(self, identifiant: str) -> Panier:
        try:
            return self._paniers[identifiant]
        except KeyError:
            raise RessourceIntrouvable(f"Panier {identifiant} introuvable") from None

    def historique(self, identifiant: str) -> Historique:
        """Les actions annulables de ce panier (pattern Command)."""
        self.obtenir(identifiant)  # RessourceIntrouvable si le panier n'existe pas
        return self._historiques[identifiant]


class DepotCommandes:
    def __init__(self) -> None:
        self._commandes: dict[str, Commande] = {}

    def ajouter(self, commande: Commande) -> None:
        self._commandes[commande.numero] = commande

    def obtenir(self, numero: str) -> Commande:
        try:
            return self._commandes[numero]
        except KeyError:
            raise RessourceIntrouvable(f"Commande {numero} introuvable") from None

    def toutes(self) -> list[Commande]:
        return list(self._commandes.values())
