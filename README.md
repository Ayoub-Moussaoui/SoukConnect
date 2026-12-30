# SoukConnect

Plateforme SaaS de vente en ligne pour les coopératives d'artisans marocains.
Projet fil rouge du module M114 · Développement web et génie logiciel (INNIA, Settat).

## Binôme

| Nom | Compte GitHub | Rôle au TP1 |
|---|---|---|
| Ayoub MOUSSAOUI | @Ayoub-Moussaoui | travail individuel (pilote et copilote) |

## Installer le projet

```bash
git clone https://github.com/Ayoub-Moussaoui/SoukConnect.git
cd SoukConnect
python3 -m venv .venv
# Windows (PowerShell) : .venv\Scripts\Activate.ps1
# Linux / macOS        : source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Lancer les tests

```bash
python -m pytest
```

## Structure du dépôt

```
soukconnect/   code de l'application (paquet Python)
tests/         tests automatisés (pytest)
web/           pages web (ateliers A1 à A3, interface du TP8)
docs/          conception, mesures, documentation
mesures/       scripts de mesure de performance (TP4, TP5)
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
- [ ] TP8 · API web et volet IA

## Fonctionnalités

- US-31 · Avis des clients livrés, masqués après trois signalements
- US-32 · Alerte à la coopérative quand il reste moins de 5 unités
- US-33 · Recherche par mots-clés, sans accents ni majuscules
- US-34 · Liste de favoris (50 produits au plus)
- US-35 · Export des ventes d'une coopérative, en CSV ou en résumé
- US-36 · Livraison à 25 DH à Casablanca et à Rabat
