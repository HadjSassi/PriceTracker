# Price Tracker By Hadj Sassi

Outil Python de suivi de prix pour produits et services, avec interface Streamlit, persistance SQLite, historique des relevés, et enregistrement d’un parcours navigateur pour retrouver automatiquement le prix.

## Structure

```text
.
├── docker-base/
│   ├── Caddyfile
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── requirements.txt
├── core/
│   ├── src/
│   └── tests/
├── .gitignore
├── Makefile
└── README.md
```

## Vision d’architecture

- `core/` : code applicatif Python organisé de façon modulaire
- `docker-base/` : conteneurisation et dépendances d’exécution
- `Makefile` : commandes de développement usuelles
- stockage local initial en SQLite avec historique des prix
- moteur d’enregistrement/rejeu basé sur Playwright

## Commandes prévues

```bash
make install
make run
make stop
make down
make cli
make ps
make lint
```

## Feuille de route

1. Squelette du projet
2. Architecture applicative modulaire
3. Persistance et historique des prix
4. Enregistrement et rejeu de parcours navigateur
5. Interface Streamlit multi-pages
6. Docker, proxy Caddy et documentation finale

