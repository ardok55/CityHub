"""Tests unitaires essentiels : modèles, analyse et import CSV."""
import csv
import tempfile
from django.test import TestCase
from django.utils import timezone
from dashboard.models import Categorie, Indicateur, Mesure, Source
from dashboard.services.analyse import AnalyseurDeDonnees
from dashboard.services.sources import SourceCSV

class AnalyseurTests(TestCase):
    def setUp(self):
        cat = Categorie.objects.create(nom='environnement')
        self.ind = Indicateur.objects.create(nom='temperature', unite='°C', categorie=cat, seuil_alerte=30)
        src = Source.objects.create(nom='capteur test', type='CSV')
        Mesure.objects.create(indicateur=self.ind, source=src, valeur=20, date_mesure=timezone.now(), localisation='Nancy')
        Mesure.objects.create(indicateur=self.ind, source=src, valeur=40, date_mesure=timezone.now(), localisation='Nancy 2')

    def test_statistiques(self):
        stats = AnalyseurDeDonnees().statistiques_par_indicateur(self.ind.id)
        self.assertEqual(stats['min'], 20)
        self.assertEqual(stats['max'], 40)

class ImportCSVTests(TestCase):
    def test_import_csv(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['date_mesure', 'indicateur', 'valeur', 'unite', 'localisation', 'categorie'])
            writer.writerow([timezone.now().isoformat(), 'humidite', '55', '%', 'Nancy', 'environnement'])
            chemin = f.name
        journal = SourceCSV(chemin, 'CSV unitaire', 'environnement').importer()
        self.assertEqual(journal.lignes_importees, 1)
        self.assertEqual(Mesure.objects.count(), 1)
