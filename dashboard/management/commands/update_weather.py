from django.core.management.base import BaseCommand
from django.utils import timezone

from dashboard.models import Categorie, Indicateur, Mesure, Source
from dashboard.services.openweather import get_weather


class Command(BaseCommand):
    help = "Récupère la météo depuis OpenWeatherMap et l'enregistre dans la base"

    def handle(self, *args, **options):
        # Appel de l'API météo
        data = get_weather()

        # Création ou récupération de la source API
        source, _ = Source.objects.get_or_create(
            nom="OpenWeatherMap",
            defaults={
                "type": "API",
                "description": "Données météo récupérées depuis OpenWeatherMap",
                "url": "https://openweathermap.org/"
            }
        )

        # Création ou récupération de la catégorie environnement
        categorie, _ = Categorie.objects.get_or_create(
            nom="environnement",
            defaults={
                "description": "Données liées à la météo et à l'environnement"
            }
        )

        # Création ou récupération de l'indicateur température
        temperature, _ = Indicateur.objects.get_or_create(
            nom="temperature",
            categorie=categorie,
            defaults={
                "unite": "°C"
            }
        )

        # Création ou récupération de l'indicateur humidité
        humidite, _ = Indicateur.objects.get_or_create(
            nom="humidite",
            categorie=categorie,
            defaults={
                "unite": "%"
            }
        )

        # Enregistrement de la température
        Mesure.objects.create(
            indicateur=temperature,
            source=source,
            valeur=data["temperature"],
            date_mesure=timezone.now(),
            localisation="Nancy",
            meta={
                "origine": "OpenWeatherMap"
            }
        )

        # Enregistrement de l'humidité
        Mesure.objects.create(
            indicateur=humidite,
            source=source,
            valeur=data["humidite"],
            date_mesure=timezone.now(),
            localisation="Nancy",
            meta={
                "origine": "OpenWeatherMap"
            }
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Météo enregistrée : {data['temperature']} °C / {data['humidite']} %"
            )
        )