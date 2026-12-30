# SoukConnect

Plateforme SaaS de vente en ligne pour les coopératives d'artisans marocains.
Projet fil rouge du module M114 · Développement web et génie logiciel (INNIA, Settat).

## Binôme

| Nom | Compte GitHub |
|---|---|
| Ayoub MOUSSAOUI (travail individuel) | @Ayoub-Moussaoui |

## Fonctionnalités

- US-31 · Avis des clients livrés, masqués après trois signalements
- US-32 · Alerte à la coopérative quand il reste moins de 5 unités
- US-33 · Recherche par mots-clés, sans accents ni majuscules
- US-34 · Liste de favoris (50 produits au plus)
- US-35 · Export des ventes d'une coopérative, en CSV ou en résumé
- US-36 · Livraison à 25 DH à Casablanca et à Rabat
- Panier : quantités, annuler et rétablir, frais de livraison annoncés avant la commande
- Interface : catégories en zellige et photos libres de droits ([crédits](web/images/CREDITS.md))

## Choix de la pile pour le TP8 (mini-ADR)

- **Décision** : API en FastAPI, dans la continuité du domaine écrit en Python aux TP2 à TP7.
- **Raisons** : validation et documentation OpenAPI intégrées (`/docs`) ; écosystème Python pour le volet IA ; aucun code métier à réécrire.
- **Conséquence** : le contrat d'API (montants en centimes, codes HTTP) est le même que celui de l'atelier A5 en NestJS.

## Installer

```bash
git clone https://github.com/Ayoub-Moussaoui/SoukConnect.git
cd SoukConnect
python3 -m venv .venv
# Windows (PowerShell) : .venv\Scripts\Activate.ps1   ·   Linux / macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Lancer

| Pour… | Commande | Puis ouvrir |
|---|---|---|
| les tests et la couverture | `python -m pytest --cov --cov-report=html` | `htmlcov/index.html` |
| l'application | `uvicorn soukconnect.api:app --reload` | http://127.0.0.1:8000/ |
| la documentation de l'API | (application lancée) | http://127.0.0.1:8000/docs |
| l'évaluation de l'assistant | `python -m mesures.evaluer_assistant` | |
| les mesures du TP5 | `python -m mesures.bench_tp5` | `docs/mesures/` |

Avec Docker, sans installer Python :

```bash
docker build -t soukconnect .
docker run -p 8000:8000 soukconnect
```

## API REST (`/api/v1`)

| Méthode | Ressource | Action | Succès | Erreurs |
|---|---|---|---|---|
| GET | `/produits?q=&categorie=&prixMin=&prixMax=` | Lister et filtrer (prix en centimes) | 200 | 422 |
| GET | `/produits/{sku}` | Détail d'un produit | 200 | 404 |
| GET | `/categories` | Arbre des catégories | 200 | |
| POST | `/paniers` | Créer un panier | 201 | |
| POST | `/paniers/{id}/lignes` | Ajouter un produit | 200 | 404, 409 stock, 422 |
| PUT | `/paniers/{id}/lignes/{sku}` | Changer la quantité | 200 | 404, 409 stock, 422 |
| DELETE | `/paniers/{id}/lignes/{sku}` | Retirer un produit | 200 | 404 |
| POST | `/paniers/{id}/annulation` | Annuler la dernière action | 200 | 404 |
| POST | `/paniers/{id}/retablissement` | Rétablir l'action annulée | 200 | 404 |
| PUT | `/paniers/{id}/client` | Coordonnées et ville de livraison | 200 | 400, 404 |
| POST | `/commandes` | Commander et payer | 201 | 400, 402 refus, 409 |
| GET | `/commandes/{numero}` | Détail (en-tête `X-Client-Email`) | 200 | 403, 404 |
| POST | `/commandes/{numero}/expedition` | Expédier (back-office) | 200 | 409 |
| DELETE | `/commandes/{numero}` | Annuler | 204 | 409 déjà expédiée |
| POST | `/assistant/questions` | Question à l'assistant | 200 | 422 |

## Architecture

```mermaid
flowchart LR
  web[web/ · HTML, CSS, JS] -->|fetch JSON| api[api.py · routes, DTO]
  api --> services[service_commande · service_catalogue]
  services --> domaine[Domaine : Produit, Panier, Commande, Paiement…]
  services --> depots[depots.py · en mémoire]
  api --> assistant[assistant.py · RAG]
  assistant --> faq[(donnees/faq/*.md)]
```

Patterns utilisés : Strategy (remises, livraison, générateur de l'assistant), Factory (moyens de paiement), Facade (`ServiceCommande`), Observer (alerte de stock), Command (annulation du panier), Composite (catégories), Repository et DTO.

## Assistant client

Recherche des passages par TF-IDF dans `donnees/faq/`, puis réponse extractive citant sa source ; refus poli sous un seuil de pertinence ; passages contenant des instructions filtrés (injection de prompt). Option : générateur local Ollama (`GenerateurOllama`), aucune donnée ne quitte le poste.
Évaluation sur 15 questions de référence : hit@1 = 93 %, hit@3 = 100 % (seuils vérifiés par `tests/test_assistant.py`).

## Qualité

[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=Ayoub-Moussaoui_SoukConnect&metric=alert_status)](https://sonarcloud.io/summary/overall?id=Ayoub-Moussaoui_SoukConnect)

Chaque pull request passe le lint, les tests et l'analyse SonarQube Cloud. État au 30 décembre 2026 : Quality Gate réussie, 97,8 % de couverture, aucun problème ouvert.

![Tableau de bord SonarQube Cloud](docs/mesures/sonarqube.png)

## Limites connues

- Données en mémoire : tout est perdu au redémarrage (une base PostgreSQL viendrait derrière les dépôts).
- Pas d'authentification réelle : l'en-tête `X-Client-Email` simule l'identité.
- Annuler une commande payée libère le stock mais ne déclenche pas de remboursement.
- L'API applique le tarif de livraison standard ; `LivraisonParVille` et les codes promo existent dans le domaine, sans être encore proposés à l'écran.
- Accès concurrents au stock non protégés (une base ferait la réservation dans une transaction).

## Structure

```
soukconnect/   code de l'application (domaine, services, API, assistant)
tests/         tests automatisés (pytest)
web/           interface du TP8 et pages des ateliers
donnees/       documents de la boutique, jeu d'évaluation, produits.json
mesures/       scripts de mesure (TP4, TP5) et d'évaluation (TP8)
docs/          conception, mesures, revues, sprint
IA.md          journal d'utilisation de l'IA
```

## Avancement

- [x] TP1 · Environnement et Git
- [x] TP2 · Modèle objet
- [x] TP3 · Héritage et interfaces
- [x] TP4 · Structures linéaires
- [x] TP5 · Arbres et complexité
- [x] TP6 · Tests et qualité
- [x] TP7 · Travail collaboratif
- [x] TP8 · API web et volet IA
