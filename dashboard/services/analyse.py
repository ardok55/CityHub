"""Calculs statistiques et préparation des données pour graphiques."""

from datetime import timedelta
from django.db.models import Avg, Max, Min, StdDev
from django.utils import timezone
from dashboard.models import Mesure


class AnalyseurDeDonnees:
    """Centralise les analyses afin de garder les vues Django simples."""

    def statistiques_par_indicateur(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):

        debut = timezone.now() - timedelta(days=jours)

        qs = Mesure.objects.filter(
            indicateur_id=indicateur_id,
            date_mesure__gte=debut
        )

        if source_id:
            qs = qs.filter(
                source_id=source_id
            )

        return qs.aggregate(
            min=Min('valeur'),
            max=Max('valeur'),
            moyenne=Avg('valeur'),
            ecart_type=StdDev('valeur')
        )

    def serie_temporelle(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):

        debut = timezone.now() - timedelta(days=jours)

        mesures = Mesure.objects.filter(
            indicateur_id=indicateur_id,
            date_mesure__gte=debut
        )

        if source_id:
            mesures = mesures.filter(
                source_id=source_id
            )

        mesures = mesures.order_by(
            'date_mesure'
        )

        return {
            'labels': [
                m.date_mesure.strftime(
                    '%d/%m/%Y %H:%M'
                )
                for m in mesures
            ],
            'valeurs': [
                m.valeur
                for m in mesures
            ],
        }

    def tendance_simple(
        self,
        indicateur_id,
        jours=30,
        source_id=None
    ):

        stats = self.statistiques_par_indicateur(
            indicateur_id,
            jours,
            source_id
        )

        qs = Mesure.objects.filter(
            indicateur_id=indicateur_id
        )

        if source_id:
            qs = qs.filter(
                source_id=source_id
            )

        derniere = qs.order_by(
            '-date_mesure'
        ).first()

        if not derniere or stats['moyenne'] is None:
            return 'données insuffisantes'

        if derniere.valeur > stats['moyenne']:
            return 'hausse'

        if derniere.valeur < stats['moyenne']:
            return 'baisse'

        return 'stable'