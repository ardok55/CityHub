"""
Vues Django de l'application CityDataHub.

Ce fichier regroupe les vues principales de l'application :
- affichage du dashboard principal ;
- import de fichiers CSV ;
- mise à jour des données météo via OpenWeatherMap ;
- mise à jour du trafic via TomTom Traffic ;
- affichage de la carte mobilité ;
- déconnexion utilisateur.

Les vues font le lien entre :
- les templates HTML ;
- les modèles Django ;
- les services externes/API ;
- les traitements métier.
"""

# ============================================================================
# IMPORTS STANDARD PYTHON
# ============================================================================

import os
import json


# ============================================================================
# IMPORTS DJANGO
# ============================================================================

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required, permission_required
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from django.utils import timezone


# ============================================================================
# IMPORTS APPLICATION
# ============================================================================

from .forms import CSVUploadForm

from .models import (
    Alerte,
    Categorie,
    Indicateur,
    Mesure,
    Source,
)

from .services.analyse import AnalyseurDeDonnees
from .services.sources import SourceCSV, SourceAPI
from .services.openweather import get_weather
from .services.tomtom import get_trafic
from .services.velostan import get_stations


# ============================================================================
# AUTHENTIFICATION
# ============================================================================

def logout_view(request):
    """
    Déconnecte l'utilisateur courant et le redirige vers la page de connexion.

    Django 5 utilise une vue de déconnexion qui peut nécessiter une requête POST.
    Cette vue personnalisée permet une déconnexion simple depuis un lien du menu.
    """

    # Suppression de la session utilisateur
    logout(request)

    # Redirection vers la page de login
    return redirect("login")


# ============================================================================
# DASHBOARD PRINCIPAL
# ============================================================================

@login_required
def dashboard(request):
    """
    Affiche le tableau de bord principal.

    Cette vue prépare les données nécessaires au template dashboard.html :
    - liste des indicateurs disponibles ;
    - filtre de période ;
    - filtre de source ;
    - statistiques ;
    - série temporelle pour Chart.js ;
    - alertes actives ;
    - nombre total de mesures.

    Le dashboard permet de visualiser les mesures issues :
    - des imports CSV ;
    - des API Open Data ;
    - des mises à jour manuelles depuis les boutons.
    """

    # ------------------------------------------------------------------------
    # Récupération des indicateurs disponibles
    # ------------------------------------------------------------------------
    # On exclut certains indicateurs qui sont désormais mieux représentés
    # sur la carte mobilité plutôt que dans un graphique classique.
    indicateurs = Indicateur.objects.select_related(
        "categorie"
    ).exclude(
        nom__in=[
            "occupation_parking",
        ]
    )

    # ------------------------------------------------------------------------
    # Indicateur sélectionné
    # ------------------------------------------------------------------------
    # Si aucun indicateur n'est sélectionné dans l'URL, on prend le premier
    # indicateur disponible afin d'afficher un graphique par défaut.
    indicateur_id = request.GET.get("indicateur") or (
        indicateurs.first().id if indicateurs else None
    )

    # ------------------------------------------------------------------------
    # Période sélectionnée
    # ------------------------------------------------------------------------
    # La valeur vient du filtre HTML :
    # 7 jours, 30 jours, 90 jours, 365 jours.
    jours = int(
        request.GET.get(
            "jours",
            30
        )
    )

    # ------------------------------------------------------------------------
    # Source sélectionnée
    # ------------------------------------------------------------------------
    # Permet de filtrer les données affichées :
    # CSV, OpenWeatherMap, TomTom, etc.
    source_id = request.GET.get("source")

    # Instance du service d'analyse
    analyseur = AnalyseurDeDonnees()

    # Valeurs par défaut si aucun indicateur n'est disponible
    serie = {
        "labels": [],
        "valeurs": []
    }

    stats = {}

    # ------------------------------------------------------------------------
    # Calcul des données du graphique et des statistiques
    # ------------------------------------------------------------------------
    if indicateur_id:

        # Série temporelle utilisée par Chart.js
        serie = analyseur.serie_temporelle(
            indicateur_id,
            jours=jours,
            source_id=source_id
        )

        # Statistiques : min, max, moyenne, écart-type
        stats = analyseur.statistiques_par_indicateur(
            indicateur_id,
            jours=jours,
            source_id=source_id
        )

    # ------------------------------------------------------------------------
    # Préparation du contexte envoyé au template
    # ------------------------------------------------------------------------
    contexte = {
        "indicateurs": indicateurs,
        "indicateur_id": int(indicateur_id) if indicateur_id else None,
        "jours": jours,
        "serie": serie,
        "stats": stats,

        # Alertes non traitées affichées sur le dashboard
        "alertes": Alerte.objects.filter(
            traitee=False
        ).select_related(
            "mesure__indicateur"
        )[:10],

        # Nombre total de mesures stockées
        "nb_mesures": Mesure.objects.count(),

        # Liste des catégories disponibles
        "categories": Categorie.objects.all(),

        # Liste des sources disponibles dans le filtre
        # On masque "Trafic Routier", car la donnée trafic est désormais
        # principalement exploitée dans la carte mobilité.
        "sources": Source.objects.exclude(
            nom__in=[
                "Trafic Routier",
            ]
        ),

        # Source actuellement sélectionnée
        "source_id": source_id,
    }

    return render(
        request,
        "dashboard/dashboard.html",
        contexte
    )


# ============================================================================
# IMPORT CSV
# ============================================================================

@login_required
@permission_required(
    "dashboard.add_mesure",
    raise_exception=True
)
def import_csv(request):
    """
    Gère l'import de fichiers CSV depuis l'interface web.

    Fonctionnement :
    1. L'utilisateur sélectionne un fichier CSV.
    2. Le fichier est stocké temporairement dans le dossier media/imports.
    3. La classe SourceCSV lit et normalise les données.
    4. Les mesures sont enregistrées en base.
    5. Un message indique le nombre de lignes importées ou rejetées.
    """

    # ------------------------------------------------------------------------
    # Cas où le formulaire est soumis
    # ------------------------------------------------------------------------
    if request.method == "POST":

        form = CSVUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            # Récupération du fichier envoyé par l'utilisateur
            fichier = form.cleaned_data["fichier"]

            # Stockage temporaire dans MEDIA_ROOT/imports
            fs = FileSystemStorage(
                location=settings.MEDIA_ROOT / "imports"
            )

            nom_fichier = fs.save(
                fichier.name,
                fichier
            )

            chemin = fs.path(
                nom_fichier
            )

            # Création d'une source CSV métier
            source = SourceCSV(
                chemin_fichier=chemin,
                nom=form.cleaned_data["source_nom"],
                categorie_defaut=form.cleaned_data["categorie_nom"],
            )

            # Import réel des données en base
            journal = source.importer(
                utilisateur=request.user
            )

            # Message utilisateur après import
            messages.info(
                request,
                f"Import terminé : "
                f"{journal.lignes_importees} lignes importées, "
                f"{journal.lignes_rejetees} rejetées."
            )

            return redirect("dashboard")

    # ------------------------------------------------------------------------
    # Cas où l'utilisateur arrive simplement sur la page d'import
    # ------------------------------------------------------------------------
    else:
        form = CSVUploadForm()

    return render(
        request,
        "dashboard/import_csv.html",
        {
            "form": form
        }
    )


# ============================================================================
# EXEMPLE API OPEN DATA
# ============================================================================

@login_required
@permission_required(
    "dashboard.add_mesure",
    raise_exception=True
)
def update_api(request):
    """
    Exemple générique d'intégration d'une API Open Data.

    Cette vue montre le principe d'une source API paramétrable :
    - URL ;
    - mapping des champs ;
    - catégorie cible.

    Elle peut être conservée comme exemple pédagogique pour la soutenance,
    même si les intégrations principales sont aujourd'hui :
    - OpenWeatherMap ;
    - TomTom Traffic ;
    - VélOstan.
    """

    api = SourceAPI(
        nom="Exemple API Open Data",
        url=(
            "https://opendata.paris.fr/api/explore/v2.1/catalog/"
            "datasets/qualite-de-lair-france/records?limit=10"
        ),
        categorie_defaut="environnement",
        mapping={
            "date_mesure": "date",
            "valeur": "valeur",
            "indicateur_nom": "qualite_air",
            "unite": "indice",
            "localisation": "nom_com",
        }
    )

    try:
        # Import des données depuis l'API
        journal = api.importer(
            utilisateur=request.user
        )

        messages.success(
            request,
            f"API mise à jour : "
            f"{journal.lignes_importees} mesures importées."
        )

    except Exception as exc:
        # Affichage d'un message utilisateur en cas d'erreur API
        messages.error(
            request,
            f"Erreur API : {exc}"
        )

    return redirect("dashboard")


# ============================================================================
# MISE À JOUR MÉTÉO OPENWEATHERMAP
# ============================================================================

@login_required
def update_weather(request):
    """
    Met à jour les données météo via OpenWeatherMap.

    La vue récupère :
    - la température ;
    - l'humidité.

    Puis elle crée deux nouvelles mesures en base :
    - une mesure pour l'indicateur "temperature" ;
    - une mesure pour l'indicateur "humidite".

    Ces données sont ensuite visibles dans le dashboard via les filtres.
    """

    # Appel au service OpenWeatherMap
    data = get_weather()

    # Création ou récupération de la source OpenWeatherMap
    source, _ = Source.objects.get_or_create(
        nom="OpenWeatherMap",
        defaults={
            "type": "API"
        }
    )

    # Récupération des indicateurs existants
    temperature = Indicateur.objects.get(
        nom="temperature"
    )

    humidite = Indicateur.objects.get(
        nom="humidite"
    )

    # Enregistrement de la température
    Mesure.objects.create(
        indicateur=temperature,
        source=source,
        valeur=data["temperature"],
        date_mesure=timezone.now(),
        localisation="Nancy"
    )

    # Enregistrement de l'humidité
    Mesure.objects.create(
        indicateur=humidite,
        source=source,
        valeur=data["humidite"],
        date_mesure=timezone.now(),
        localisation="Nancy"
    )

    messages.success(
        request,
        f"Météo mise à jour : "
        f"{data['temperature']} °C - "
        f"{data['humidite']} %"
    )

    return redirect("dashboard")


# ============================================================================
# MISE À JOUR TRAFIC TOMTOM
# ============================================================================

@login_required
def update_trafic(request):
    """
    Met à jour les données de trafic routier via TomTom Traffic.

    La fonction TomTom retourne notamment :
    - vitesse actuelle ;
    - vitesse en condition fluide ;
    - niveau de congestion.

    Dans le dashboard, on enregistre principalement la vitesse actuelle.
    La carte mobilité utilise aussi ces données pour les KPI trafic.
    """

    # Appel au service TomTom Traffic
    data = get_trafic()

    # Création ou récupération de la source TomTom
    source, _ = Source.objects.get_or_create(
        nom="TomTom Traffic",
        defaults={
            "type": "API"
        }
    )

    # Récupération de l'indicateur trafic
    trafic = Indicateur.objects.get(
        nom="trafic_routier"
    )

    # Enregistrement de la vitesse actuelle comme mesure
    Mesure.objects.create(
        indicateur=trafic,
        source=source,
        valeur=data["vitesse"],
        date_mesure=timezone.now(),
        localisation="Nancy"
    )

    messages.success(
        request,
        f"Trafic mis à jour : "
        f"{data['vitesse']} km/h "
        f"(libre : {data['vitesse_libre']} km/h)"
    )

    return redirect("dashboard")


# ============================================================================
# CARTE MOBILITÉ
# ============================================================================

@login_required
def map_view(request):
    """
    Affiche la carte mobilité CityDataHub.

    Cette vue centralise plusieurs données temps réel :
    - clé TomTom pour afficher la carte ;
    - stations VélOstan avec vélos disponibles ;
    - données trafic TomTom ;
    - parkings affichés sur la carte ;
    - KPI de synthèse.

    Les données sont envoyées au template sous forme :
    - de dictionnaires Python classiques ;
    - de JSON pour être exploitées en JavaScript côté navigateur.
    """

    # ------------------------------------------------------------------------
    # Récupération des stations VélOstan
    # ------------------------------------------------------------------------
    stations = get_stations()

    # ------------------------------------------------------------------------
    # Récupération du trafic temps réel TomTom
    # ------------------------------------------------------------------------
    trafic = get_trafic()

    # ------------------------------------------------------------------------
    # Parkings actuellement définis en statique
    # ------------------------------------------------------------------------
    # Cette structure pourra être remplacée plus tard par une vraie API
    # Grand Nancy si un endpoint exploitable est validé.
    parkings = [
        {
            "nom": "Saint-Sébastien",
            "lat": 48.6906,
            "lon": 6.1828,
            "places": 120
        },
        {
            "nom": "Gare",
            "lat": 48.6890,
            "lon": 6.1739,
            "places": 80
        }
    ]

    # ------------------------------------------------------------------------
    # Calcul des KPI vélos
    # ------------------------------------------------------------------------
    total_velos = sum(
        station["velos"]
        for station in stations
    )

    total_places_velos = sum(
        station["places"]
        for station in stations
    )

    # ------------------------------------------------------------------------
    # Calcul des KPI parkings
    # ------------------------------------------------------------------------
    total_places_parkings = sum(
        parking["places"]
        for parking in parkings
    )

    # ------------------------------------------------------------------------
    # Envoi des données au template
    # ------------------------------------------------------------------------
    return render(
        request,
        "dashboard/map.html",
        {
            # Clé TomTom pour l'affichage de la carte
            "tomtom_key": os.getenv("TOMTOM_API_KEY"),

            # Données vélos
            "stations": stations,
            "stations_json": json.dumps(stations),

            # Données parkings
            "parkings_json": json.dumps(parkings),

            # Données trafic
            "trafic": trafic,

            # KPI
            "total_velos": total_velos,
            "total_places_velos": total_places_velos,
            "total_places_parkings": total_places_parkings,
        }
    )