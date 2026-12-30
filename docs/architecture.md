# Architecture de SoukConnect (TP8)

Une seule application, découpée en couches. Chaque couche ne dépend que de celles qui sont en dessous.

```mermaid
flowchart TD
  web["Interface · web/"] -->|"HTTP, JSON"| api["API · api.py, schemas.py"]
  api --> services["Services · service_commande, service_catalogue"]
  api --> assistant["Assistant · assistant.py"]
  api --> depots["Dépôts · depots.py"]
  services --> depots
  services --> domaine["Domaine · produit, panier, commande, paiement, livraison"]
  depots --> domaine
  assistant --> faq[("donnees/faq/*.md")]
```

| Couche | Rôle | Ce qu'elle ne fait pas |
|---|---|---|
| Interface | Afficher, envoyer les saisies à l'API | Aucun calcul de prix ni de stock |
| API | Valider les entrées, déléguer, traduire les erreurs en codes HTTP | Aucune règle métier |
| Services | Enchaîner les étapes d'un cas d'usage | Ne connaissent pas HTTP |
| Dépôts | Ranger et retrouver paniers et commandes | Aucune règle métier |
| Domaine | Porter les règles : stock, prix, statuts, paiements | Ne connaît ni l'API ni le stockage |

`donnees_demo.py` assemble le tout au démarrage : il crée les objets et les relie. Les routes reçoivent ensuite cet état par injection de dépendances.

## Parcours d'une commande

1. `POST /api/v1/commandes` arrive dans `api.py`, qui valide le corps avec `CommandeIn`.
2. `MoyenPaiementFactory` crée le moyen de paiement demandé.
3. `ServiceCommande.passer_commande` réserve le stock, puis débite le client.
4. Si le paiement est refusé, le stock est libéré et le panier rendu : l'API répond 402.
5. Sinon la commande est enregistrée et l'événement `commande_payee` publié. `AlerteStock` y réagit sans que le service la connaisse.

## Décisions

| Décision | Raison | Contrepartie |
|---|---|---|
| Une seule application plutôt que des microservices | Un seul développeur, un seul déploiement, des appels directs faciles à tester | Tout se déploie et s'arrête ensemble |
| Stockage en mémoire derrière des dépôts | Rien à installer ; une base PostgreSQL pourra offrir les mêmes méthodes | Données perdues au redémarrage |
| Montants en centimes entiers dans l'API | Pas d'arrondi en JSON ni en JavaScript | Conversion à l'entrée et à la sortie |
| Assistant extractif par défaut | Hors ligne, gratuit, réponse toujours sourcée | Il cite un passage, il ne reformule pas |

## Limites

- Le stock n'est pas protégé contre deux commandes simultanées : une base ferait la réservation dans une transaction.
- L'en-tête `X-Client-Email` simule l'identité, et il est facultatif : sans lui, l'API montre la commande à quiconque en connaît le numéro.
