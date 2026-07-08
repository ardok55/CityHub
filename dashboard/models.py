"""
Modèles de données CityDataHub.

Ce fichier définit la structure relationnelle de la base de données.

Le cahier des charges impose au minimum :

    - sources
    - catégories
    - indicateurs
    - mesures
    - alertes

Une table supplémentaire ImportJournal a été ajoutée
pour assurer :

    - la traçabilité des imports ;
    - le suivi d'exploitation ;
    - l'audit des traitements ;
    - certaines exigences RGPD.

Relations principales :

    Categorie
        │
        ▼
    Indicateur
        │
        ▼
      Mesure
     ▲      ▲
     │      │
 Source   Alerte

ImportJournal permet de suivre tous les imports
CSV et API réalisés dans l'application.
"""

# ============================================================================
# IMPORTS DJANGO
# ============================================================================

# Permet d'accéder au modèle utilisateur configuré dans Django.
from django.conf import settings

# Base ORM Django.
from django.db import models


# ============================================================================
# CATÉGORIES
# ============================================================================

class Categorie(models.Model):
    """
    Représente une catégorie métier.

    Exemples :

        - environnement
        - mobilité
        - équipements

    Chaque indicateur appartient à une catégorie.
    """

    # Nom unique de la catégorie.
    nom = models.CharField(
        max_length=100,
        unique=True
    )

    # Description libre.
    description = models.TextField(
        blank=True
    )

    class Meta:
        # Tri alphabétique automatique.
        ordering = ["nom"]

    def __str__(self):
        return self.nom


# ============================================================================
# SOURCES DE DONNÉES
# ============================================================================

class Source(models.Model):
    """
    Représente l'origine d'une donnée.

    Exemples :

        - OpenWeatherMap
        - TomTom Traffic
        - Import CSV
        - Saisie manuelle

    Une mesure doit obligatoirement être rattachée
    à une source.
    """

    # Types de sources autorisées.
    TYPE_CHOICES = [
        ("CSV", "CSV"),
        ("API", "API"),
        ("MANUEL", "Manuel")
    ]

    # Nom de la source.
    nom = models.CharField(
        max_length=150,
        unique=True
    )

    # Type de source.
    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES
    )

    # Description libre.
    description = models.TextField(
        blank=True
    )

    # URL utilisée lorsqu'il s'agit d'une API.
    url = models.URLField(
        blank=True
    )

    # Active ou non.
    active = models.BooleanField(
        default=True
    )

    # Date de création dans l'application.
    date_creation = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.nom} ({self.type})"


# ============================================================================
# INDICATEURS
# ============================================================================

class Indicateur(models.Model):
    """
    Représente un indicateur métier.

    Exemples :

        - temperature
        - humidite
        - trafic_routier
        - occupation_parking
        - disponibilite_velos

    Les mesures sont stockées pour un indicateur donné.
    """

    # Nom métier de l'indicateur.
    nom = models.CharField(
        max_length=150
    )

    # Unité de mesure.
    #
    # Exemple :
    #   °C
    #   %
    #   km/h
    unite = models.CharField(
        max_length=50
    )

    # Catégorie associée.
    categorie = models.ForeignKey(
        Categorie,
        on_delete=models.PROTECT,
        related_name="indicateurs"
    )

    # Seuil déclenchant une alerte.
    seuil_alerte = models.FloatField(
        null=True,
        blank=True
    )

    class Meta:

        # Empêche deux indicateurs identiques
        # dans une même catégorie.
        constraints = [
            models.UniqueConstraint(
                fields=["nom", "categorie"],
                name="uq_indicateur_categorie"
            )
        ]

        # Index SQL pour accélérer les recherches.
        indexes = [
            models.Index(fields=["nom"]),
            models.Index(fields=["categorie"])
        ]

    def __str__(self):
        return f"{self.nom} ({self.unite})"


# ============================================================================
# MESURES
# ============================================================================

class Mesure(models.Model):
    """
    Représente une valeur mesurée à un instant donné.

    Exemple :

        Température :
            27.2 °C

        Humidité :
            63 %

        Trafic :
            1450 véhicules/h

    C'est la table principale du projet.
    Elle contient l'ensemble des données historisées.
    """

    # Indicateur concerné.
    indicateur = models.ForeignKey(
        Indicateur,
        on_delete=models.CASCADE,
        related_name="mesures"
    )

    # Source de la mesure.
    source = models.ForeignKey(
        Source,
        on_delete=models.PROTECT,
        related_name="mesures"
    )

    # Valeur numérique.
    valeur = models.FloatField()

    # Date et heure de mesure.
    date_mesure = models.DateTimeField()

    # Ville ou localisation.
    localisation = models.CharField(
        max_length=150,
        blank=True
    )

    # Métadonnées facultatives au format JSON.
    meta = models.JSONField(
        default=dict,
        blank=True
    )

    # Date d'insertion en base.
    date_insertion = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:

        # Interdit les doublons.
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "indicateur",
                    "source",
                    "date_mesure",
                    "localisation"
                ],
                name="uq_mesure_ind_source_date_lieu"
            )
        ]

        # Optimisation des performances SQL.
        indexes = [

            # Recherche par date
            models.Index(
                fields=["date_mesure"]
            ),

            # Recherche par indicateur + date
            models.Index(
                fields=["indicateur", "date_mesure"]
            ),

            # Recherche par source + date
            models.Index(
                fields=["source", "date_mesure"]
            ),
        ]

    def __str__(self):
        return (
            f"{self.indicateur.nom}="
            f"{self.valeur} "
            f"{self.indicateur.unite}"
        )


# ============================================================================
# ALERTES
# ============================================================================

class Alerte(models.Model):
    """
    Alerte automatiquement générée lorsqu'un seuil est dépassé.

    Exemple :

        température > 35°C

            ⇒ création d'une alerte

    Les alertes sont ensuite affichées dans
    le dashboard principal.
    """

    # Niveaux de gravité disponibles.
    NIVEAU_CHOICES = [
        ("INFO", "Info"),
        ("WARNING", "Warning"),
        ("CRITICAL", "Critique")
    ]

    # Une alerte correspond à une mesure.
    mesure = models.OneToOneField(
        Mesure,
        on_delete=models.CASCADE,
        related_name="alerte"
    )

    # Niveau de gravité.
    niveau = models.CharField(
        max_length=20,
        choices=NIVEAU_CHOICES
    )

    # Message affiché à l'utilisateur.
    message = models.CharField(
        max_length=255
    )

    # Statut de traitement.
    traitee = models.BooleanField(
        default=False
    )

    # Date de création.
    date_creation = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.niveau}: {self.message}"


# ============================================================================
# JOURNAL D'IMPORT
# ============================================================================

class ImportJournal(models.Model):
    """
    Journal technique des imports.

    Ce modèle permet de suivre :

        - les imports CSV ;
        - les imports API ;
        - les erreurs éventuelles ;
        - les statistiques d'import.

    Son rôle est essentiel pour :
        - la supervision ;
        - l'audit ;
        - le support utilisateur ;
        - la traçabilité.
    """

    # Nom du fichier ou URL importée.
    fichier = models.CharField(
        max_length=255,
        blank=True
    )

    # Source concernée.
    source = models.ForeignKey(
        Source,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Utilisateur ayant lancé l'import.
    utilisateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    # Nombre de lignes lues.
    lignes_lues = models.PositiveIntegerField(
        default=0
    )

    # Nombre de lignes importées.
    lignes_importees = models.PositiveIntegerField(
        default=0
    )

    # Nombre de lignes rejetées.
    lignes_rejetees = models.PositiveIntegerField(
        default=0
    )

    # Statut du traitement.
    #
    # Exemples :
    #   EN_COURS
    #   TERMINE
    #   ERREUR
    statut = models.CharField(
        max_length=30,
        default="EN_COURS"
    )

    # Message d'erreur éventuel.
    message = models.TextField(
        blank=True
    )

    # Date de début du traitement.
    date_debut = models.DateTimeField(
        auto_now_add=True
    )

    # Date de fin du traitement.
    date_fin = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        # Affichage du plus récent au plus ancien.
        ordering = ["-date_debut"]

    def __str__(self):
        return (
            f"Import {self.id} - "
            f"{self.statut} "
            f"({self.lignes_importees} lignes)"
        )