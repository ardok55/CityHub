"""
Service de simulation du trafic routier.

Ce module génère des données fictives de trafic afin de :

    - tester le dashboard ;
    - tester les graphiques ;
    - alimenter la base de données pendant le développement.

Ce service a été utilisé avant l'intégration
de l'API TomTom Traffic.

Il peut être conservé comme outil de démonstration
ou pour effectuer des tests lorsque l'API réelle
n'est pas disponible.
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Génération de valeurs aléatoires
import random


# ============================================================================
# SIMULATION DU TRAFIC ROUTIER
# ============================================================================

def get_trafic():
    """
    Génère une valeur de trafic aléatoire.

    Retour :
        dict

        {
            "trafic_routier": valeur
        }

    La valeur représente un volume de trafic simulé
    exprimé en véhicules par heure.

    Exemple :

        {
            "trafic_routier": 1845
        }

    Utilisation :
        - tests du dashboard ;
        - alimentation de la base ;
        - démonstration hors connexion.

    Remarque :
        Dans la version finale du projet,
        ce service est remplacé par le module
        tomtom.py utilisant l'API TomTom Traffic.
    """

    return {
        "trafic_routier": random.randint(800, 2500)
    }