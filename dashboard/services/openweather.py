"""
Service OpenWeatherMap.

Ce module est responsable de la récupération des données météo
temps réel utilisées par CityDataHub.

Données récupérées :
- température
- humidité

Les données sont ensuite enregistrées dans la base de données
via la vue update_weather().
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Accès aux variables d'environnement
import os

# Bibliothèque permettant d'effectuer des requêtes HTTP
import requests


# ============================================================================
# FONCTION DE RÉCUPÉRATION MÉTÉO
# ============================================================================

def get_weather():
    """
    Interroge l'API OpenWeatherMap afin d'obtenir
    les conditions météorologiques actuelles.

    Ville utilisée :
        Nancy (France)

    Retour :
        dict :

        {
            "temperature": valeur_en_degC,
            "humidite": valeur_en_pourcentage
        }

    Exception :
        Génère une erreur si l'API retourne un code différent de 200.
    """

    # ------------------------------------------------------------------------
    # Récupération de la clé API depuis le fichier .env
    # ------------------------------------------------------------------------
    api_key = os.getenv("OPENWEATHER_API_KEY")

    # ------------------------------------------------------------------------
    # Construction de l'URL OpenWeatherMap
    #
    # Paramètres :
    # - Nancy, France
    # - unités métriques (°C)
    # - clé API personnelle
    # ------------------------------------------------------------------------
    url = (
        "https://api.openweathermap.org/data/2.5/weather"
        "?q=Nancy,FR"
        "&units=metric"
        f"&appid={api_key}"
    )

    # ------------------------------------------------------------------------
    # Appel HTTP vers l'API
    # ------------------------------------------------------------------------
    r = requests.get(url)

    # Conversion de la réponse JSON en dictionnaire Python
    data = r.json()

    # ------------------------------------------------------------------------
    # Contrôle de la réponse API
    #
    # Le code 200 indique que la requête a réussi.
    # Tout autre code génère une exception.
    # ------------------------------------------------------------------------
    if r.status_code != 200:
        raise Exception(
            f"Erreur API météo : {data}"
        )

    # ------------------------------------------------------------------------
    # Extraction des données utiles
    #
    # OpenWeatherMap retourne beaucoup d'informations.
    # Pour CityDataHub nous conservons uniquement :
    # - la température
    # - l'humidité
    # ------------------------------------------------------------------------
    return {
        "temperature": data["main"]["temp"],
        "humidite": data["main"]["humidity"],
    }