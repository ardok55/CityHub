"""Modèles relationnels de CityDataHub.

Le cahier des charges demande au minimum les tables : sources, catégories,
indicateurs, mesures et alertes. J'ajoute ImportJournal pour tracer les imports,
ce qui est utile pour l'audit, le RGPD et le suivi d'exploitation.
"""
from django.conf import settings
from django.db import models


class Categorie(models.Model):
    """Regroupe les indicateurs par thème : environnement, mobilité, équipements."""
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Source(models.Model):
    """Décrit l'origine d'une donnée : CSV, API ou autre connecteur."""
    TYPE_CHOICES = [('CSV', 'CSV'), ('API', 'API'), ('MANUEL', 'Manuel')]
    nom = models.CharField(max_length=150, unique=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField(blank=True)
    url = models.URLField(blank=True)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.nom} ({self.type})'


class Indicateur(models.Model):
    """Représente une mesure : température, pollution, trafic, disponibilité vélo."""
    nom = models.CharField(max_length=150)
    unite = models.CharField(max_length=50)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name='indicateurs')
    seuil_alerte = models.FloatField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['nom', 'categorie'], name='uq_indicateur_categorie')]
        indexes = [models.Index(fields=['nom']), models.Index(fields=['categorie'])]

    def __str__(self):
        return f'{self.nom} ({self.unite})'


class Mesure(models.Model):
    """Valeur mesurée à une date donnée pour un indicateur et une source."""
    indicateur = models.ForeignKey(Indicateur, on_delete=models.CASCADE, related_name='mesures')
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name='mesures')
    valeur = models.FloatField()
    date_mesure = models.DateTimeField()
    localisation = models.CharField(max_length=150, blank=True)
    meta = models.JSONField(default=dict, blank=True)
    date_insertion = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['indicateur', 'source', 'date_mesure', 'localisation'],
                name='uq_mesure_ind_source_date_lieu'
            )
        ]
        indexes = [
            models.Index(fields=['date_mesure']),
            models.Index(fields=['indicateur', 'date_mesure']),
            models.Index(fields=['source', 'date_mesure']),
        ]

    def __str__(self):
        return f'{self.indicateur.nom}={self.valeur} {self.indicateur.unite}'


class Alerte(models.Model):
    """Alerte créée lorsqu'une mesure dépasse le seuil défini sur l'indicateur."""
    NIVEAU_CHOICES = [('INFO', 'Info'), ('WARNING', 'Warning'), ('CRITICAL', 'Critique')]
    mesure = models.OneToOneField(Mesure, on_delete=models.CASCADE, related_name='alerte')
    niveau = models.CharField(max_length=20, choices=NIVEAU_CHOICES)
    message = models.CharField(max_length=255)
    traitee = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.niveau}: {self.message}'


class ImportJournal(models.Model):
    """Journal technique des imports pour superviser les traitements massifs."""
    fichier = models.CharField(max_length=255, blank=True)
    source = models.ForeignKey(Source, on_delete=models.SET_NULL, null=True, blank=True)
    utilisateur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    lignes_lues = models.PositiveIntegerField(default=0)
    lignes_importees = models.PositiveIntegerField(default=0)
    lignes_rejetees = models.PositiveIntegerField(default=0)
    statut = models.CharField(max_length=30, default='EN_COURS')
    message = models.TextField(blank=True)
    date_debut = models.DateTimeField(auto_now_add=True)
    date_fin = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-date_debut']
