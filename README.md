# Price Tracker By Hadj Sassi

Application Python de web scraping orientée suivi de prix pour produits et services.

Le projet fournit :

- une interface **Streamlit** multi-pages ;
- une base **SQLite** pour stocker les produits, les recettes de tracking et l’historique ;
- un moteur **Playwright** pour enregistrer un parcours utilisateur puis le rejouer ;
- un socle **Docker + Caddy** pour une exécution conteneurisée simple.

## Fonctionnalités

- création de fiches produit ou service ;
- enregistrement d’une recette de navigation pour atteindre un prix ;
- sélection du prix dans la page cible via un raccourci clavier ;
- rejeu de la recette pour relire automatiquement le prix ;
- conservation de l’historique des snapshots ;
- dashboard avec état de tracking et histogrammes.

## Structure du projet

```text
.
├── docker-base/
│   ├── Caddyfile
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
├── core/
│   ├── pyproject.toml
│   ├── src/price_tracker/
│   │   ├── application/
│   │   ├── domain/
│   │   ├── infrastructure/
│   │   ├── presentation/
│   │   ├── app.py
│   │   └── bootstrap.py
│   └── tests/
├── .dockerignore
├── .gitignore
├── Makefile
└── README.md
```

## Architecture

Le code dans `core/src/price_tracker/` suit une séparation en couches :

- `domain/` : entités métier ;
- `application/` : contrats, DTOs, services métier ;
- `infrastructure/` : persistance SQLAlchemy et moteur navigateur Playwright ;
- `presentation/` : pages Streamlit et helpers UI ;
- `bootstrap.py` : composition des dépendances.

Les fichiers restent volontairement petits et spécialisés pour garder une base modulaire et lisible.

## Pages Streamlit

### Home

- synthèse globale ;
- état des recettes configurées ;
- dernier prix connu par produit ;
- histogramme d’évolution.

### Add Product

- création via formulaire ;
- enregistrement du navigateur (mode local) ;
- fallback sur enregistrement manuel pour Docker.

### Record Manual

- enregistrement manuel des étapes via formulaire ;
- instructions CLI pour enregistrement local interactif ;
- compatible avec environnement Docker sans X11.

### Detail

- fiche produit ;
- recette enregistrée ;
- lancement manuel d'un nouveau snapshot ;
- historique détaillé des prix.

### Edit

- modification des fiches existantes ;
- ajustement de la fréquence de vérification ;
- update du titre, URL, description et image.

### Schedule

- configuration des horaires de vérification pour chaque produit ;
- affichage du prochain relevé estimé ;
- test manuel des vérifications.

## Comment fonctionne l'enregistrement

### Mode graphique (local)

Quand l'utilisateur lance l'enregistrement sur une machine avec affichage X11 :

1. un navigateur Playwright s'ouvre ;
2. l'utilisateur navigue manuellement jusqu'au produit/service ;
3. les clics, saisies et navigations principales sont mémorisés ;
4. lorsque le curseur survole le prix, l'utilisateur appuie sur `Alt` + `Shift` + `P` ;
5. le sélecteur CSS du prix est sauvegardé ;
6. à la fermeture du navigateur, la recette est persistée en base.

### Mode manuel (Docker/headless)

Dans un environnement sans affichage (Docker, serveur, CI/CD) :

1. Accédez à la page **Record Manual** ;
2. Saisissez manuellement les étapes :
   - `navigate https://example.com/product`
   - `click .expand-details`
   - `fill .quantity 1`
3. Indiquez le sélecteur CSS du prix : `.price`, `#product-price`, etc.
4. Sauvegardez la recette ;

### CLI local (recommandé pour precision)

Sur votre machine locale, utilisez :

```bash
PYTHONPATH=core/src python -m price_tracker.cli record \
  --product-id <PRODUCT_ID> \
  --start-url <URL>
```

Le navigateur s'ouvrira en mode graphique pour enregistrement interactif.

## Base de données

Le projet utilise SQLite par défaut.

Les informations persistées incluent :

- les produits et services ;
- les recettes de tracking ;
- les étapes enregistrées ;
- les snapshots de prix historiques.

## Prérequis locaux

- Python 3.12+
- Docker + Docker Compose

## Commandes Makefile

```bash
make install
make run
make stop
make down
make cli
make ps
make lint
```

Commande supplémentaire utile :

```bash
make test
```

## Installation locale

```bash
make install
```

Cette commande :

- crée `core/data` et `core/runtime` ;
- installe les dépendances Python ;
- installe Chromium pour Playwright.

## Lancer en local sans Docker

```bash
PYTHONPATH=core/src streamlit run core/src/price_tracker/app.py
```

## Lancer avec Docker

```bash
make run
make ps
```

L'application est ensuite disponible via Caddy sur :

- `http://localhost:8080`

## Vérifications qualité

```bash
make lint
make test
```

## Notes importantes

- la première version du recorder cible les actions `navigate`, `click` et `fill` ;
- l’extraction de prix repose sur le texte retourné par le sélecteur enregistré ;
- le parseur gère les formats courants comme `99,99 €` ou `$1,299.50`.

## Pistes d’évolution

- planification automatique des relevés ;
- notifications en cas de baisse de prix ;
- support multi-utilisateur ;
- export CSV/JSON de l’historique ;
- stratégies plus robustes de génération de sélecteurs.


