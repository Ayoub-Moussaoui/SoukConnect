# Prédictions · TP4

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Pile (LIFO) sur une `list` | Empiler et dépiler au sommet | O(1) amorti |
| Préparer les commandes dans l'ordre d'arrivée | File (FIFO), `deque` | Enfiler en queue, défiler en tête | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage, `dict` | Recherche par clé | O(1) en moyenne |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | — | Décaler tous les éléments restants | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits, elle prendra 100 unités pour 100 000.
