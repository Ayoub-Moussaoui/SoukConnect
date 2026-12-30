# Sprint du TP7

## Objectif du sprint

Un client trouve, garde et note ses produits ; une coopérative suit son stock et ses ventes.

## Backlog du sprint

| US | Titre | Points | Développeur | Relecteur binôme | Relecteur croisé | Branche | PR | État |
|---|---|---|---|---|---|---|---|---|
| US-31 | Avis clients | 3 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-31-avis | #13 | Fusionnée |
| US-32 | Alerte de stock bas | 2 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-32-alerte-stock | #11 | Fusionnée |
| US-33 | Recherche par mots-clés | 3 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-33-recherche | #12 | Fusionnée |
| US-34 | Liste de favoris | 1 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-34-favoris | #8 | Fusionnée |
| US-35 | Export des ventes d'une coopérative | 3 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-35-export-ventes | #10 | Fusionnée |
| US-36 | Frais de livraison par ville | 3 | Ayoub MOUSSAOUI | — (travail individuel) | | feature/us-36-livraison | #9 | Fusionnée |

## Definition of Done

Tests verts (un par scénario) · lint propre · CI verte · Quality Gate réussie · revue approuvée par deux relecteurs · IA.md à jour.

## Daily (5 minutes, à mi-séance)

| Membre | Hier / depuis le début | Aujourd'hui / d'ici la fin | Blocage |
|---|---|---|---|
| Ayoub | Sprint préparé, `main` protégée, une branche et une pull request par story (US-31 à US-36) | Résoudre le conflit du README, fusionner l'US-34, étiqueter `tp7` | Pas de relecteur : je travaille seul |

## Rétrospective

| Commencer | Arrêter | Continuer |
|---|---|---|
| Trouver un relecteur avant de fusionner | Fusionner sans relecture | Écrire les tests d'acceptation avant le code |
| Configurer SonarQube dès le TP6 | Pousser sur `main` avant la fin de la CI (US-34) | Une branche et une pull request par story |

Indicateur DORA du sprint : nombre de fusions sur `main` pendant la séance = 7 (préparation du sprint et six user stories)
