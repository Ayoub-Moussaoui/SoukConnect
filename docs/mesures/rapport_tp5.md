# Rapport de mesures · TP5

Binôme : Ayoub MOUSSAOUI (travail individuel) · Date : 30/12/2026 · Machine : processeur Intel(R) Core(TM) i7-8565U CPU @ 1.80GHz, mémoire 15 Go, Python 3.14

## 1. Prédictions (écrites AVANT de lancer le script)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n) | 100 unités |
| Recherche dans l'arbre binaire (prix aléatoires) | O(h + k), h de l'ordre de log n | environ 1,7 unité |
| Liste triée + bisect | O(log n + k) | environ 1,7 unité |
| Construction de l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par 4 |

## 2. Mesures

Tableau affiché par `python -m mesures.bench_tp5` (temps par requête, médiane de 5 séries).

| n | hauteur de l'arbre | linéaire (ms) | arbre (ms) | bisect (ms) |
|---|---|---|---|---|
| 1 000 | 23 | 0,1845 | 0,0072 | 0,0018 |
| 10 000 | 30 | 1,5014 | 0,0053 | 0,0019 |
| 100 000 | 39 | 18,8178 | 0,0069 | 0,0032 |

Arbre dégénéré (prix insérés dans l'ordre croissant) :

| n | hauteur | construction (ms) |
|---|---|---|
| 1 000 | 1 000 | 131,8 |
| 2 000 | 2 000 | 492,7 |
| 4 000 | 4 000 | 2 095,3 |

![Courbe temps = f(n)](courbe_tp5.png)

## 3. Interprétation

1. **Prédiction et mesure.** De n = 1 000 à n = 100 000, le filtre linéaire prend 102 fois plus de temps (100 prédit) : O(n) est confirmé. Liste triée + bisect : × 1,8, proche des 1,7 prédits. Pour l'arbre dégénéré, doubler n multiplie la construction par 3,7 puis 4,3 (4 prédit) : O(n²) est confirmé.
2. **Écarts.** L'arbre reste plat (× 0,96 au lieu de 1,7), alors que sa hauteur passe de 23 à 39. Chaque requête renvoie environ 10 produits quel que soit n : ce coût fixe k pèse autant que la descente, et des durées de quelques microsecondes sont sensibles au bruit de la machine. L'arbre est 2 à 4 fois plus lent que bisect pour une complexité voisine : il suit des nœuds dispersés en mémoire et compare des `Decimal` dans une boucle Python, alors que `bisect` est écrit en C et parcourt une liste compacte.
3. **Recommandation.** Pour l'écran « produits entre 100 et 300 DH », l'arbre répond environ 2 700 fois plus vite que le filtre linéaire à n = 100 000, et 26 fois plus vite à n = 1 000. Je recommande la liste triée + bisect si le catalogue change peu : c'est la plus rapide, mais une insertion y coûte O(n). Si les produits changent souvent, l'arbre convient, à condition de rester équilibré (arbre rouge-noir ou AVL) : rempli dans l'ordre des prix, il dégénère en liste de hauteur n et la recherche redevient O(n).
4. **Limite de la mesure.** Les fourchettes sont choisies pour contenir environ 10 produits. Avec une fourchette large comme 100 à 300 DH sur un grand catalogue, k domine et l'écart avec le filtre linéaire se réduit.
