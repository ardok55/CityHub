"""Commande Django pour importer un CSV sans passer par l'interface web."""
from django.core.management.base import BaseCommand
from dashboard.services.sources import SourceCSV

class Command(BaseCommand):
    help = 'Importe un fichier CSV CityDataHub'

    def add_arguments(self, parser):
        parser.add_argument('csv_path')
        parser.add_argument('--source', required=True)
        parser.add_argument('--category', required=True)

    def handle(self, *args, **options):
        source = SourceCSV(options['csv_path'], options['source'], options['category'])
        journal = source.importer()
        self.stdout.write(self.style.SUCCESS(
            f"Import terminé : {journal.lignes_importees} importées, {journal.lignes_rejetees} rejetées"
        ))
