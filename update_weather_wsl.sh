#!/usr/bin/env bash

# ============================================================================
# AUTOMATISATION OPENWEATHERMAP POUR CITYDATAHUB
#
# Ce script est exécuté depuis WSL.
# Il utilise l'environnement Python Windows du projet Django.
#
# La commande Django update_weather :
#   1. interroge OpenWeatherMap ;
#   2. récupère la température et l'humidité ;
#   3. crée les mesures dans la base de données ;
#   4. rend les données disponibles dans le dashboard.
# ============================================================================

# Arrêt du script en cas d'erreur.
set -Eeuo pipefail

# ---------------------------------------------------------------------------
# CHEMINS DU PROJET
# ---------------------------------------------------------------------------

# Chemin WSL vers le projet situé sur le disque C: de Windows.
PROJECT_DIR="/mnt/c/Users/u008812/Desktop/citydatahub_project"

# Interpréteur Python de l'environnement virtuel Windows.
PYTHON_EXE="$PROJECT_DIR/.venv/Scripts/python.exe"

# Fichier manage.py de l'application Django.
MANAGE_PY="$PROJECT_DIR/manage.py"

# Dossier destiné à recevoir les journaux d'exécution.
LOG_DIR="$PROJECT_DIR/logs"

# Fichier de journal de la collecte météo.
LOG_FILE="$LOG_DIR/update_weather.log"

# ---------------------------------------------------------------------------
# PRÉPARATION DU JOURNAL
# ---------------------------------------------------------------------------

# Création du dossier logs s'il n'existe pas.
mkdir -p "$LOG_DIR"

# Inscription de la date et de l'heure de début.
{
    echo "============================================================"
    echo "Début de la collecte : $(date '+%d/%m/%Y %H:%M:%S')"
} >> "$LOG_FILE"

# ---------------------------------------------------------------------------
# CONTRÔLES AVANT EXÉCUTION
# ---------------------------------------------------------------------------

# Vérification de l'environnement Python.
if [ ! -f "$PYTHON_EXE" ]; then
    echo "ERREUR : interpréteur Python introuvable : $PYTHON_EXE" \
        >> "$LOG_FILE"
    exit 1
fi

# Vérification du fichier manage.py.
if [ ! -f "$MANAGE_PY" ]; then
    echo "ERREUR : manage.py introuvable : $MANAGE_PY" \
        >> "$LOG_FILE"
    exit 1
fi

# ---------------------------------------------------------------------------
# EXÉCUTION DE LA COMMANDE DJANGO
# ---------------------------------------------------------------------------

# Positionnement à la racine du projet.
#
# Cette étape est importante pour que Django retrouve :
#   - le fichier .env ;
#   - la base db.sqlite3 ;
#   - les modules du projet.
cd "$PROJECT_DIR"

# Lancement de la collecte météo.
#
# La sortie standard et les erreurs sont envoyées dans le journal.
if "$PYTHON_EXE" manage.py update_weather >> "$LOG_FILE" 2>&1; then
    echo "Résultat : collecte terminée avec succès" >> "$LOG_FILE"
else
    CODE_RETOUR=$?
    echo "Résultat : échec avec le code $CODE_RETOUR" >> "$LOG_FILE"
    exit "$CODE_RETOUR"
fi

# Date et heure de fin.
echo "Fin de la collecte : $(date '+%d/%m/%Y %H:%M:%S')" \
    >> "$LOG_FILE"

echo >> "$LOG_FILE"
