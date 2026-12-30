# Rapport de mesures · TP5

Binôme : Ayoub MOUSSAOUI (travail individuel) · Date : 30/12/2026 · Machine : processeur Intel(R) Core(TM) i7-8565U CPU @ 1.80GHz, mémoire 15 Go, Python 3.14

## 1. Prédictions (écrites AVANT de lancer le script)

| Opération | Complexité prédite | Temps prédit pour n = 100 000 si n = 1 000 prend 1 unité |
|---|---|---|
| Filtre linéaire d'une fourchette de prix | O(n) | 100 unités |
| Recherche dans l'arbre binaire (prix aléatoires) | O(h + k), h de l'ordre de log n | environ 1,7 unité |
| Liste triée + bisect | O(log n + k) | environ 1,7 unité |
| Construction de l'arbre avec des prix déjà triés | O(n²) | doubler n multiplie le temps par 4 |
