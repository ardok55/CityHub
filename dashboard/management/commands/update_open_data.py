"""Commande d'exemple pour lancer les connecteurs API."""
from django.core.management.base import BaseCommand
from dashboard.services.sources import SourceAPI

class Command(BaseCommand):
    help = 'Met à jour les données depuis les APIs open data configurées'

    def handle(self, *args, **options):
        self.stdout.write('Exemple : configurez ici vos trois APIs réelles avec leurs mappings.')
        # Laisser volontairement explicite pour pouvoir l'expliquer en soutenance.
