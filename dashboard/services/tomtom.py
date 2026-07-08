"""
Service TomTom Traffic.

Ce module est responsable de la récupération des données
de circulation routière en temps réel depuis l'API TomTom.

Les données sont utilisées dans :

    - le dashboard CityDataHub ;
    - la carte mobilité ;
    - les KPI trafic.

Informations récupérées :

    - vitesse actuelle ;
    - vitesse théorique sans trafic ;
    - niveau de congestion.

Ville utilisée :
    Nancy (France)
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Permet de récupérer les variables d'environnement
# stockées dans le fichier .env.
import os

# Bibliothèque utilisée pour effectuer les appels HTTP.
import requests


# ============================================================================
# FONCTION DE RÉCUPÉRATION DU TRAFIC
# ============================================================================

def get_trafic():
    """
    Interroge l'API TomTom Traffic.

    Retour :
        dict

        {
            "vitesse": vitesse_actuelle,
            "vitesse_libre": vitesse_theorique,
            "congestion": perte_de_vitesse
        }

    Exemple :

        {
            "vitesse": 35,
            "vitesse_libre": 50,
            "congestion": 15
        }

    Ces informations sont ensuite utilisées
    dans le dashboard et la carte mobilité.
    """

    # ------------------------------------------------------------------------
    # Récupération de la clé API depuis le fichier .env
    # ------------------------------------------------------------------------
    api_key = os.getenv("TOMTOM_API_KEY")

    # ------------------------------------------------------------------------
    # Coordonnées GPS du centre-ville de Nancy
    #
    # Latitude  : 48.6921
    # Longitude : 6.1844
    #
    # Le trafic est calculé autour de ce point.
    # ------------------------------------------------------------------------
    lat = 48.6921
    lon = 6.1844

    # ------------------------------------------------------------------------
    # Construction de l'URL TomTom Traffic
    #
    # flowSegmentData :
    #     informations trafic sur un segment routier.
    #
    # absolute :
    #     vitesse réelle en km/h.
    #
    # point :
    #     position GPS analysée.
    # ------------------------------------------------------------------------
    url = (
        "https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"
        f"?key={api_key}"
        f"&point={lat},{lon}"
    )

    # ------------------------------------------------------------------------
    # Appel HTTP vers l'API TomTom
    # ------------------------------------------------------------------------
    r = requests.get(url)

    # ------------------------------------------------------------------------
    # Affichage du statut HTTP dans la console
    #
    # Utile pour le débogage pendant le développement.
    #
    # Exemple :
    #     STATUS = 200
    # ------------------------------------------------------------------------
    print("STATUS =", r.status_code)

    # Conversion de la réponse JSON en dictionnaire Python
    data = r.json()

    # Affichage de la réponse brute pour faciliter
    # le débogage ou les tests.
    print(data)

    # ------------------------------------------------------------------------
    # Extraction des données utiles
    #
    # currentSpeed :
    #     vitesse constatée actuellement.
    #
    # freeFlowSpeed :
    #     vitesse théorique si le trafic était fluide.
    #
    # congestion :
    #     différence entre vitesse libre et vitesse réelle.
    # ------------------------------------------------------------------------
    return {

        # Vitesse réelle observée
        "vitesse": data["flowSegmentData"]["currentSpeed"],

        # Vitesse théorique sans trafic
        "vitesse_libre": data["flowSegmentData"]["freeFlowSpeed"],

        # Calcul simplifié du niveau de congestion
        "congestion": (
            data["flowSegmentData"]["freeFlowSpeed"]
            - data["flowSegmentData"]["currentSpeed"]
        )
    }