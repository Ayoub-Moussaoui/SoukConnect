# Prédictions · TP4

| Besoin de SoukConnect | Structure choisie | Opération dominante | Complexité prédite |
|---|---|---|---|
| Annuler la dernière modification du panier | Pile (LIFO) sur une `list` | Empiler et dépiler au sommet | O(1) amorti |
| Préparer les commandes dans l'ordre d'arrivée | File (FIFO), `deque` | Enfiler en queue, défiler en tête | O(1) |
| Retrouver un produit par sa référence (SKU) | Table de hachage, `dict` | Recherche par clé | O(1) en moyenne |
| Retirer le premier élément d'une liste Python (`list.pop(0)`) | — | Décaler tous les éléments restants | O(n) |

Prédiction : si la recherche linéaire prend 1 unité pour 1 000 produits, elle prendra 100 unités pour 100 000.

## Mesures

Tableau affiché par `python -m mesures.mesure_tp4` (médiane de 5 séries, Python 3.14).

| n | linéaire (ms) | index (ms) | vider avec `pop(0)` (ms) | vider avec `popleft` (ms) |
|---|---|---|---|---|
| 1 000 | 0,08742 | 0,00020 | 0,17776 | 0,09251 |
| 10 000 | 0,98097 | 0,00019 | 11,34789 | 0,77478 |
| 100 000 | 12,27851 | 0,00019 | 1613,38873 | 7,11874 |

## Interprétation

Quand n est multiplié par 10 :

| Opération | de 1 000 à 10 000 | de 10 000 à 100 000 | Prédiction |
|---|---|---|---|
| Recherche linéaire | × 11,2 | × 12,5 | × 10, conforme à O(n) |
| Index (`dict`) | × 1 | × 1 | × 1, conforme à O(1) |
| Vider avec `pop(0)` | × 64 | × 142 | × 100 : n retraits en O(n), soit O(n²) |
| Vider avec `popleft` | × 8,4 | × 9,2 | × 10 : n retraits en O(1), soit O(n) |

- De 1 000 à 100 000 produits, la recherche linéaire prend 140 fois plus de temps, pour 100 prédit. L'ordre de grandeur est bon ; l'écart vient probablement du cache du processeur, qui ne contient plus tous les produits.
- `pop(0)` s'écarte de × 100 dans les deux sens. Sur une petite liste, le coût fixe de l'appel domine le décalage ; sur une grande, le décalage domine.
- Un seul `pop(0)` sur 100 000 éléments coûte environ 0,016 ms en moyenne : il paraît instantané. Mais vider la liste en demande 100 000, et chacun décale tous les éléments restants, soit environ n²/2 décalages. Au total 1,6 s, contre 7 ms avec une `deque`.
