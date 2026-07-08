"""
Service VélOstan'lib.

Ce module est responsable de la récupération des données
temps réel du réseau VélOstan'lib de Nancy.

Les informations récupérées sont utilisées dans :

    - la carte mobilité ;
    - les KPI mobilité ;
    - l'affichage des stations de vélos.

Données récupérées :

    - nom de la station ;
    - coordonnées GPS ;
    - nombre de vélos disponibles ;
    - nombre de places libres.

Source :
    API GBFS (General Bikeshare Feed Specification)
    fournie par VélOstan'lib.
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Bibliothèque utilisée pour effectuer
# les appels HTTP vers l'API VélOstan.
import requests


# ============================================================================
# RÉCUPÉRATION DES STATIONS VÉLOSTAN
# ============================================================================

def get_stations():
    """
    Récupère les informations des stations VélOstan.

    Deux APIs sont utilisées :

        station_information.json
            → informations statiques :
                - nom
                - latitude
                - longitude

        station_status.json
            → informations temps réel :
                - vélos disponibles
                - places libres

    Retour :
        liste de dictionnaires

        Exemple :

        [
            {
                "nom": "Gare",
                "lat": 48.689,
                "lon": 6.174,
                "velos": 8,
                "places": 5
            }
        ]
    """

    # ------------------------------------------------------------------------
    # URL des informations statiques
    #
    # Contient :
    # - nom de la station
    # - coordonnées GPS
    # ------------------------------------------------------------------------
    infos_url = (
        "https://api.cyclocity.fr/contracts/nancy/gbfs/v2/"
        "station_information.json"
    )

    # ------------------------------------------------------------------------
    # URL des informations temps réel
    #
    # Contient :
    # - vélos disponibles
    # - emplacements libres
    # ------------------------------------------------------------------------
    status_url = (
        "https://api.cyclocity.fr/contracts/nancy/gbfs/v2/"
        "station_status.json"
    )

    # ------------------------------------------------------------------------
    # Appel API : informations des stations
    # ------------------------------------------------------------------------
    infos = requests.get(infos_url).json()

    # ------------------------------------------------------------------------
    # Appel API : état temps réel des stations
    # ------------------------------------------------------------------------
    status = requests.get(status_url).json()

    # ------------------------------------------------------------------------
    # Dictionnaire temporaire
    #
    # La clé utilisée est station_id afin de pouvoir fusionner
    # les données provenant des deux APIs.
    # ------------------------------------------------------------------------
    stations = {}

    # ------------------------------------------------------------------------
    # Première étape :
    # chargement des informations statiques
    # ------------------------------------------------------------------------
    for station in infos["data"]["stations"]:

        stations[station["station_id"]] = {

            # Nom de la station
            "nom": station["name"],

            # Latitude GPS
            "lat": station["lat"],

            # Longitude GPS
            "lon": station["lon"],
        }

    # ------------------------------------------------------------------------
    # Deuxième étape :
    # ajout des données temps réel
    # ------------------------------------------------------------------------
    for station in status["data"]["stations"]:

        station_id = station["station_id"]

        # Vérification que la station existe déjà
        # dans les informations statiques.
        if station_id in stations:

            # Nombre de vélos actuellement disponibles
            stations[station_id]["velos"] = (
                station["num_bikes_available"]
            )

            # Nombre d'emplacements libres
            stations[station_id]["places"] = (
                station["num_docks_available"]
            )

    # ------------------------------------------------------------------------
    # Transformation du dictionnaire en liste
    #
    # Ce format est plus simple à exploiter :
    # - dans Django
    # - dans les templates HTML
    # - dans JavaScript
    # - sur la carte TomTom
    # ------------------------------------------------------------------------
    return list(stations.values())