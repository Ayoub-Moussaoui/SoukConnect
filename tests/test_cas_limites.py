"""TP6 : cas d'erreur que le rapport de couverture montrait jamais exécutés."""

from decimal import Decimal

import pytest

from soukconnect.categories import Categorie
from soukconnect.client import Client
from soukconnect.commande import Commande
from soukconnect.cooperative import Cooperative
from soukconnect.exceptions import PanierVide
from soukconnect.file_commandes import FileChainee, FileVide
from soukconnect.pile import Pile, PileVide
from soukconnect.produit import ProduitEnStock, ProduitSurMesure


def test_le_sommet_d_une_pile_se_lit_sans_depiler():
    pile = Pile()
    pile.empiler("A")
    assert pile.sommet() == "A"
    assert len(pile) == 1


def test_le_sommet_d_une_pile_vide():
    with pytest.raises(PileVide):
        Pile().sommet()


def test_la_tete_d_une_file_vide():
    with pytest.raises(FileVide):
        FileChainee().tete()


@pytest.mark.parametrize(
    "creer",
    [
        lambda: Client(" ", "y@example.ma", "Fès"),
        lambda: Cooperative(" ", "Safi"),
        lambda: Categorie(" "),
        lambda: ProduitEnStock("ARG-250", " ", Decimal("10")),
    ],
    ids=["client", "coopérative", "catégorie", "produit"],
)
def test_un_nom_vide_est_refuse(creer):
    with pytest.raises(ValueError, match="nom"):
        creer()


def test_un_stock_initial_negatif_est_refuse():
    with pytest.raises(ValueError):
        ProduitEnStock("ARG-250", "Huile", Decimal("10"), -1)


@pytest.mark.parametrize("poids", ["0", "-1"])
def test_un_produit_physique_a_un_poids(poids):
    with pytest.raises(ValueError):
        ProduitEnStock("ARG-250", "Huile", Decimal("10"), 1, poids_kg=Decimal(poids))
    with pytest.raises(ValueError):
        ProduitSurMesure("TAP-90", "Tapis", Decimal("10"), 5, Decimal(poids))


def test_reapprovisionner_augmente_le_stock(huile):
    huile.reapprovisionner(5)
    assert huile.stock == 25


def test_une_cooperative_ne_publie_pas_le_produit_d_une_autre(huile):
    with pytest.raises(ValueError, match="autre coopérative"):
        Cooperative("Coopérative Fakhar", "Safi").publier(huile)


def test_une_commande_sans_ligne_est_refusee(youssef):
    with pytest.raises(PanierVide):
        Commande(youssef, [])
