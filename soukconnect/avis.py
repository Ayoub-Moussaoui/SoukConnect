"""Avis clients (US-31) : seul un client livré note un produit, une seule fois."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

from soukconnect.client import Client
from soukconnect.commande import Commande, StatutCommande
from soukconnect.exceptions import ErreurSoukConnect
from soukconnect.produit import Produit

NOTE_MINIMUM, NOTE_MAXIMUM = 1, 5
LONGUEUR_MAX_COMMENTAIRE = 500
SEUIL_SIGNALEMENTS = 3
DIXIEME = Decimal("0.1")


class AvisRefuse(ErreurSoukConnect):
    """L'avis ne respecte pas les règles de publication."""


@dataclass
class Avis:
    client: Client
    produit: Produit
    note: int
    commentaire: str
    signalements: set[str] = field(default_factory=set)  # e-mails : un signalement par client

    def est_visible(self) -> bool:
        return len(self.signalements) < SEUIL_SIGNALEMENTS


class ServiceAvis:
    def __init__(self) -> None:
        self._avis: dict[str, dict[str, Avis]] = {}  # SKU → e-mail du client → avis

    def publier(
        self,
        client: Client,
        produit: Produit,
        note: int,
        commentaire: str,
        commandes: Iterable[Commande],
    ) -> Avis:
        """Publie l'avis ou lève AvisRefuse avec la raison du refus."""
        if not NOTE_MINIMUM <= note <= NOTE_MAXIMUM:
            raise AvisRefuse(f"La note va de {NOTE_MINIMUM} à {NOTE_MAXIMUM}")
        if len(commentaire) > LONGUEUR_MAX_COMMENTAIRE:
            raise AvisRefuse(f"Le commentaire dépasse {LONGUEUR_MAX_COMMENTAIRE} caractères")
        if not any(self._a_recu(commande, client, produit) for commande in commandes):
            raise AvisRefuse("Seul un client qui a reçu ce produit peut le noter")
        avis_du_produit = self._avis.setdefault(produit.sku, {})
        if client.email in avis_du_produit:
            raise AvisRefuse("Un seul avis par client et par produit")
        avis = Avis(client, produit, note, commentaire.strip())
        avis_du_produit[client.email] = avis
        return avis

    def signaler(self, avis: Avis, client: Client) -> None:
        avis.signalements.add(client.email)

    def avis_visibles(self, produit: Produit) -> list[Avis]:
        return [a for a in self._avis.get(produit.sku, {}).values() if a.est_visible()]

    def note_moyenne(self, produit: Produit) -> Decimal | None:
        """Moyenne des avis visibles, au dixième ; None s'il n'y en a aucun."""
        notes = [avis.note for avis in self.avis_visibles(produit)]
        if not notes:
            return None
        return (Decimal(sum(notes)) / len(notes)).quantize(DIXIEME, rounding=ROUND_HALF_UP)

    @staticmethod
    def _a_recu(commande: Commande, client: Client, produit: Produit) -> bool:
        return (
            commande.client == client
            and commande.statut is StatutCommande.LIVREE
            and any(ligne.produit == produit for ligne in commande.lignes)
        )
