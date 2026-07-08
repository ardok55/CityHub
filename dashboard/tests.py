"""
Tests unitaires de CityDataHub.

Objectif :

Vérifier le bon fonctionnement des composants critiques
de l'application :

    - calculs statistiques ;
    - import CSV ;
    - création des mesures.

Ces tests permettent de garantir que les principales
fonctionnalités du projet continuent de fonctionner après
une évolution du code.

Les tests sont exécutés avec :

    python manage.py test
"""

# ============================================================================
# IMPORTS PYTHON
# ============================================================================

# Permet de générer dynamiquement un fichier temporaire
# utilisé pour les tests d'import CSV.
import csv
import tempfile


# ============================================================================
# IMPORTS DJANGO
# ============================================================================

# Classe de base utilisée pour les tests Django.
from django.test import TestCase

# Gestion des dates compatibles Django.
from django.utils import timezone


# ============================================================================
# IMPORTS DE L'APPLICATION
# ============================================================================

from dashboard.models import (
    Categorie,
    Indicateur,
    Mesure,
    Source
)

from dashboard.services.analyse import AnalyseurDeDonnees
from dashboard.services.sources import SourceCSV


# ============================================================================
# TESTS DU MODULE D'ANALYSE
# ============================================================================

class AnalyseurTests(TestCase):
    """
    Vérifie le bon fonctionnement du module AnalyseurDeDonnees.

    Les données de test sont créées dans une base temporaire
    isolée afin de ne pas impacter les données réelles.
    """

    def setUp(self):
        """
        Préparation des données de test.

        Création :

            - d'une catégorie ;
            - d'un indicateur ;
            - d'une source ;
            - de deux mesures.

        Les valeurs utilisées permettront de vérifier les
        calculs statistiques.
        """

        # Création d'une catégorie environnement
        cat = Categorie.objects.create(
            nom="environnement"
        )

        # Création d'un indicateur température
        self.ind = Indicateur.objects.create(
            nom="temperature",
            unite="°C",
            categorie=cat,
            seuil_alerte=30
        )

        # Création d'une source fictive
        src = Source.objects.create(
            nom="capteur test",
            type="CSV"
        )

        # Première mesure
        Mesure.objects.create(
            indicateur=self.ind,
            source=src,
            valeur=20,
            date_mesure=timezone.now(),
            localisation="Nancy"
        )

        # Seconde mesure
        Mesure.objects.create(
            indicateur=self.ind,
            source=src,
            valeur=40,
            date_mesure=timezone.now(),
            localisation="Nancy 2"
        )

    def test_statistiques(self):
        """
        Vérifie le calcul des statistiques.

        Les mesures créées sont :

            20
            40

        Les résultats attendus sont :

            min = 20
            max = 40
        """

        stats = AnalyseurDeDonnees().statistiques_par_indicateur(
            self.ind.id
        )

        # Vérification de la valeur minimale
        self.assertEqual(
            stats["min"],
            20
        )

        # Vérification de la valeur maximale
        self.assertEqual(
            stats["max"],
            40
        )


# ============================================================================
# TESTS DE L'IMPORT CSV
# ============================================================================

class ImportCSVTests(TestCase):
    """
    Vérifie le bon fonctionnement de l'import CSV.

    Le test :

        - génère un fichier CSV temporaire ;
        - lance l'import ;
        - vérifie la création des mesures.
    """

    def test_import_csv(self):
        """
        Test complet d'import CSV.

        Étapes :

            1. Création d'un fichier temporaire.
            2. Écriture d'un enregistrement.
            3. Import via SourceCSV.
            4. Vérification du journal.
            5. Vérification de la base de données.
        """

        # --------------------------------------------------------------------
        # Création d'un fichier CSV temporaire
        # --------------------------------------------------------------------
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".csv",
            delete=False,
            encoding="utf-8",
            newline=""
        ) as f:

            writer = csv.writer(f)

            # Entête du CSV
            writer.writerow(
                [
                    "date_mesure",
                    "indicateur",
                    "valeur",
                    "unite",
                    "localisation",
                    "categorie"
                ]
            )

            # Ligne de données à importer
            writer.writerow(
                [
                    timezone.now().isoformat(),
                    "humidite",
                    "55",
                    "%",
                    "Nancy",
                    "environnement"
                ]
            )

            # Mémorisation du chemin du fichier
            chemin = f.name

        # --------------------------------------------------------------------
        # Lancement de l'import
        # --------------------------------------------------------------------
        journal = SourceCSV(
            chemin,
            "CSV unitaire",
            "environnement"
        ).importer()

        # --------------------------------------------------------------------
        # Vérification du journal d'import
        # --------------------------------------------------------------------
        self.assertEqual(
            journal.lignes_importees,
            1
        )

        # --------------------------------------------------------------------
        # Vérification de la création d'une mesure
        # --------------------------------------------------------------------
        self.assertEqual(
            Mesure.objects.count(),
            1
        )