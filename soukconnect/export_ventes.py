"""Export des ventes d'une coopérative (US-35) : pattern Template Method."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from decimal import Decimal

from soukconnect.commande import Commande, LigneCommande, StatutCommande

STATUTS_VENDUS = frozenset({StatutCommande.PAYEE, StatutCommande.EXPEDIEE, StatutCommande.LIVREE})
Vente = tuple[Commande, LigneCommande]


class ExportVentes(ABC):
    def exporter(self, commandes: Iterable[Commande], cooperative: str) -> str:
        """La méthode patron : l'enchaînement est fixe, seul le format varie."""
        return self.formater(self.selectionner(commandes, cooperative))

    def selectionner(self, commandes: Iterable[Commande], cooperative: str) -> list[Vente]:
        """Les lignes vendues par la coopérative ; montants avant remise de commande."""
        return [
            (commande, ligne)
            for commande in commandes
            if commande.statut in STATUTS_VENDUS
            for ligne in commande.lignes
            if ligne.produit.cooperative is not None
            and ligne.produit.cooperative.nom == cooperative
        ]

    @abstractmethod
    def formater(self, ventes: list[Vente]) -> str:
        """Met en forme les ventes sélectionnées."""


class ExportCSV(ExportVentes):
    ENTETE = "commande;sku;quantite;montant"

    def formater(self, ventes: list[Vente]) -> str:
        lignes = [
            f"{commande.numero};{ligne.produit.sku};{ligne.quantite};{ligne.sous_total():.2f}"
            for commande, ligne in ventes
        ]
        return "\n".join([self.ENTETE, *lignes]) + "\n"


class ExportTexte(ExportVentes):
    def formater(self, ventes: list[Vente]) -> str:
        total = sum((ligne.sous_total() for _, ligne in ventes), Decimal("0"))
        return f"{len(ventes)} ligne(s) vendue(s), total {total:.2f} DH"
