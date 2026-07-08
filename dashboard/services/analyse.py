"""
Analyseur de données CityDataHub.

Ce module centralise tous les calculs statistiques utilisés
par le tableau de bord afin de garder les vues Django simples
et lisibles.

Fonctionnalités :
- calcul de statistiques (min, max, moyenne, écart-type)
- préparation des séries temporelles pour Chart.js
- calcul d'une tendance simple (hausse / baisse / stable)
"""

# ============================================================================
# IMPORTS
# ============================================================================

# Permet de calculer une date de début :
# exemple : aujourd'hui - 30 jours
from datetime import timedelta

# Fonctions d'agrégation SQL Django
from django.db.models import Avg, Max, Min, StdDev

# Gestion des dates et fuseaux horaires Django
from django.utils import timezone

# Modèle contenant toutes les mesures historiques
from dashboard.models import Mesure


# ============================================================================
# CLASSE D'ANALYSE
# ============================================================================

class AnalyseurDeDonnees:
    """
    Classe métier responsable des analyses statistiques.

    Cette classe permet de centraliser tous les traitements
    liés aux mesures afin d'éviter de surcharger les vues Django.

    Utilisée principalement par :
    - dashboard()
    - graphiques Chart.js
    - calculs statistiques
    """

    # ========================================================================
    # STATISTIQUES
    # ========================================================================

    def statistiques_par_indicateur(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):
        """
        Calcule les statistiques d'un indicateur.

        Paramètres :
            indicateur_id : identifiant de l'indicateur
            jours : période analysée
            source_id : filtre facultatif sur une source

        Retour :
            dictionnaire contenant :
            - min
            - max
            - moyenne
            - écart-type
        """

        # Date minimale à prendre en compte
        debut = timezone.now() - timedelta(days=jours)

        # Sélection des mesures concernées
        qs = Mesure.objects.filter(
            indicateur_id=indicateur_id,
            date_mesure__gte=debut
        )

        # Filtre par source si demandé
        if source_id:
            qs = qs.filter(
                source_id=source_id
            )

        # Calcul des statistiques directement en base SQL
        return qs.aggregate(
            min=Min('valeur'),
            max=Max('valeur'),
            moyenne=Avg('valeur'),
            ecart_type=StdDev('valeur')
        )

    # ========================================================================
    # SÉRIE TEMPORELLE
    # ========================================================================

    def serie_temporelle(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):
        """
        Prépare les données destinées au graphique Chart.js.

        Paramètres :
            indicateur_id : identifiant de l'indicateur
            jours : période affichée
            source_id : source optionnelle

        Retour :
            dictionnaire :

            {
                "labels": [...],
                "valeurs": [...]
            }

        Exemple :
            labels  = dates
            valeurs = mesures
        """

        # Date minimale retenue
        debut = timezone.now() - timedelta(days=jours)

        # Récupération des mesures
        mesures = Mesure.objects.filter(
            indicateur_id=indicateur_id,
            date_mesure__gte=debut
        )

        # Filtre éventuel par source
        if source_id:
            mesures = mesures.filter(
                source_id=source_id
            )

        # Tri chronologique pour le graphique
        mesures = mesures.order_by(
            'date_mesure'
        )

        # Construction des données pour Chart.js
        return {

            # Axe X
            'labels': [
                m.date_mesure.strftime(
                    '%d/%m/%Y %H:%M'
                )
                for m in mesures
            ],

            # Axe Y
            'valeurs': [
                m.valeur
                for m in mesures
            ],
        }

    # ========================================================================
    # TENDANCE SIMPLE
    # ========================================================================

    def tendance_simple(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):
        """
        Détermine une tendance générale.

        Principe :

        - compare la dernière mesure à la moyenne
        - retourne une tendance simplifiée

        Résultat :
            "hausse"
            "baisse"
            "stable"
            "données insuffisantes"
        """

        # Calcul des statistiques globales
        stats = self.statistiques_par_indicateur(
            indicateur_id,
            jours,
            source_id
        )

        # Récupération des mesures
        qs = Mesure.objects.filter(
            indicateur_id=indicateur_id
        )

        # Filtre éventuel par source
        if source_id:
            qs = qs.filter(
                source_id=source_id
            )

        # Dernière valeur enregistrée
        derniere = qs.order_by(
            '-date_mesure'
        ).first()

        # Cas où aucune donnée n'est disponible
        if not derniere or stats['moyenne'] is None:
            return 'données insuffisantes'

        # Dernière valeur supérieure à la moyenne
        if derniere.valeur > stats['moyenne']:
            return 'hausse'

        # Dernière valeur inférieure à la moyenne
        if derniere.valeur < stats['moyenne']:
            return 'baisse'

        # Valeur équivalente à la moyenne
        return 'stable'