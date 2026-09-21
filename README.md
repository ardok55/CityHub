<<<<<<< HEAD
# CityDataHub

Plateforme Django de collecte, stockage, analyse et visualisation de données urbaines.

Ce projet répond au cahier des charges RNCP36286BC03 :
- import CSV massif ;
- intégration de sources API open data ;
- stockage PostgreSQL ;
- analyses statistiques ;
- alertes ;
- tableau de bord web ;
- bonnes pratiques sécurité/RGPD ;
- tests et documentation.

## Installation rapide

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

deactivate 
```

## Configuration PostgreSQL

Créer une base :

```sql
CREATE DATABASE citydatahub;
CREATE USER citydatahub_user WITH PASSWORD 'azertyuiop';
GRANT ALL PRIVILEGES ON DATABASE citydatahub TO citydatahub_user;
```

Puis adapter `.env`.

## Commandes utiles

Générer un CSV de test :

```bash
python scripts/generate_large_csv.py --rows 200000 --output data/test_massif.csv
```

Importer un CSV en ligne de commande :

```bash
python manage.py import_csv data/test_massif.csv --source "CSV test" --category environnement
```

Mettre à jour depuis les APIs configurées :

```bash
python manage.py update_open_data
```

## Structure

- `dashboard/models.py` : modèles relationnels (Catégorie, Source, Indicateur, Mesure, Alerte, ImportJournal).
- `dashboard/services/sources.py` : classes orientées objet `SourceDeDonnees`, `SourceCSV`, `SourceAPI`.
- `dashboard/services/analyse.py` : statistiques, tendances et préparation des graphiques.
- `dashboard/services/openweather.py` : récupération des données météo OpenWeatherMap.
- `dashboard/services/tomtom.py` : récupération des données trafic temps réel TomTom.
- `dashboard/services/velostan.py` : récupération des stations VélOstan'lib.
- `dashboard/views.py` : dashboard, import CSV, mises à jour API et cartographie.
- `dashboard/templates/` : interface utilisateur (dashboard, import, carte mobilité, authentification).
- `dashboard/tests.py` : scénarios de tests unitaires.
- `.env` : stockage sécurisé des clés API.
- `.gitignore` : exclusion des fichiers sensibles et temporaires.

## Sécurité

Le projet active les protections Django CSRF, l'authentification, les rôles utilisateur/admin, l'usage de variables d'environnement et évite les requêtes SQL brutes non paramétrées côté application.

## Style CSS Bootstrap
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">

## TomTom API

https://api.tomtom.com/map/1/tile/basic/main/0/0/0.png?view=Unified&key=RtnrFi8IZ3vNOU9LrDWro7JboOc9zsGl
=======
# CityHub
ProjetRNCP
>>>>>>> 9b35671be8934878d0f6a1442d79f6fdd73a7e9d

## Push sur Git
git add .
git commit -m "UN NOM"
git push


## Sécurité

Mesures mises en œuvre :

- Authentification Django
- Gestion des sessions utilisateur
- Protection CSRF
- Protection Clickjacking
- Protection MIME Sniffing
- Gestion des permissions d'accès
- Isolation des clés API dans un fichier .env

## Test unitaire commande à run pour déroulé une série de test
python manage.py test dashboard -v 2

# Run WLS windows
wsl.exe -d Ubuntu-24.04
login / mdp = u008812