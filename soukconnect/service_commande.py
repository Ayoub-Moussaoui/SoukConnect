"""Service de commande : une façade qui orchestre panier, stock, paiement et événements."""

from __future__ import annotations

from decimal import Decimal

from soukconnect.commande import Commande
from soukconnect.depots import DepotCommandes
from soukconnect.evenements import Evenements
from soukconnect.exceptions import PaiementRefuse
from soukconnect.livraison import LivraisonStandard, PolitiqueLivraison
from soukconnect.paiement import MoyenPaiement
from soukconnect.panier import Panier


class ServiceCommande:
    def __init__(
        self,
        commandes: DepotCommandes,
        evenements: Evenements,
        livraison: PolitiqueLivraison | None = None,
    ):
        self._commandes = commandes
        self._evenements = evenements
        self._livraison = livraison or LivraisonStandard()

    def frais_livraison(self, panier: Panier) -> Decimal:
        """Frais annoncés avant de commander : même politique que pour la commande."""
        return self._livraison.frais(panier)

    def passer_commande(self, panier: Panier, moyen: MoyenPaiement) -> Commande:
        commande = Commande.depuis_panier(panier, livraison=self._livraison)  # réserve, vide
        try:
            commande.payer(moyen)
        except PaiementRefuse:
            commande.annuler()  # on défait : le stock est libéré…
            for ligne in commande.lignes:  # … et le client retrouve son panier
                panier.ajouter(ligne.produit, ligne.quantite)
            raise
        self._commandes.ajouter(commande)
        self._evenements.publier("commande_payee", commande)  # stock bas, e-mail…
        return commande

    def expedier(self, numero: str) -> Commande:
        commande = self._commandes.obtenir(numero)
        commande.expedier()
        return commande

    def annuler(self, numero: str) -> Commande:
        commande = self._commandes.obtenir(numero)
        commande.annuler()
        return commande
