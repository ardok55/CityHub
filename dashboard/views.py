"""Vues Django : dashboard, import CSV et mise à jour API."""
import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from django.conf import settings

from .forms import CSVUploadForm
from .models import Alerte, Categorie, Indicateur, Mesure
from .services.analyse import AnalyseurDeDonnees
from .services.sources import SourceCSV, SourceAPI

"""Vues Django : dashboard, import CSV et mise à jour API."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.core.files.storage import FileSystemStorage
from django.shortcuts import redirect, render
from django.conf import settings

from .forms import CSVUploadForm
from .models import Alerte, Categorie, Indicateur, Mesure
from .services.analyse import AnalyseurDeDonnees
from .services.sources import SourceCSV, SourceAPI
from .models import Source

from django.utils import timezone
from .models import Source
from .services.openweather import get_weather
from .services.trafic import get_trafic
from .services.tomtom import get_trafic
from dashboard.services.tomtom import get_trafic
import json

from django.contrib.auth import logout
from django.shortcuts import redirect

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    """
    Tableau de bord principal.
    """

    indicateurs = Indicateur.objects.select_related(
        'categorie'
    ).all()

    # Indicateur sélectionné
    indicateur_id = request.GET.get(
        "indicateur"
    ) or (
        indicateurs.first().id
        if indicateurs else None
    )

    # Période sélectionnée
    jours = int(
        request.GET.get(
            "jours",
            30
        )
    )

    source_id = request.GET.get("source")

    analyseur = AnalyseurDeDonnees()

    serie = {
        "labels": [],
        "valeurs": []
    }

    stats = {}

    if indicateur_id:

        serie = analyseur.serie_temporelle(
            indicateur_id,
            jours=jours,
            source_id=source_id
        )

        stats = analyseur.statistiques_par_indicateur(
            indicateur_id,
            jours=jours,
            source_id=source_id
        )

    contexte = {
        "indicateurs": indicateurs,
        "indicateur_id": int(indicateur_id)
        if indicateur_id else None,
        "jours": jours,
        "serie": serie,
        "stats": stats,
        "alertes": Alerte.objects.filter(
            traitee=False
        ).select_related(
            "mesure__indicateur"
        )[:10],
        "nb_mesures": Mesure.objects.count(),
        "categories": Categorie.objects.all(),
        "sources": Source.objects.exclude(
            nom="Trafic Routier"
        ),
        "source_id": source_id,
    }

    return render(
        request,
        "dashboard/dashboard.html",
        contexte
    )


@login_required
@permission_required(
    'dashboard.add_mesure',
    raise_exception=True
)
def import_csv(request):
    """
    Import CSV.
    """

    if request.method == "POST":

        form = CSVUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            fichier = form.cleaned_data["fichier"]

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

            source = SourceCSV(
                chemin_fichier=chemin,
                nom=form.cleaned_data["source_nom"],
                categorie_defaut=form.cleaned_data["categorie_nom"],
            )

            journal = source.importer(
                utilisateur=request.user
            )

            messages.info(
                request,
                f"Import terminé : "
                f"{journal.lignes_importees} lignes importées, "
                f"{journal.lignes_rejetees} rejetées."
            )

            return redirect("dashboard")

    else:

        form = CSVUploadForm()

    return render(
        request,
        "dashboard/import_csv.html",
        {
            "form": form
        }
    )


@login_required
@permission_required(
    'dashboard.add_mesure',
    raise_exception=True
)
def update_api(request):
    """
    Exemple API Open Data.
    """

    api = SourceAPI(
        nom="Exemple API Open Data",
        url="https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/qualite-de-lair-france/records?limit=10",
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

        journal = api.importer(
            utilisateur=request.user
        )

        messages.success(
            request,
            f"API mise à jour : "
            f"{journal.lignes_importees} mesures importées."
        )

    except Exception as exc:

        messages.error(
            request,
            f"Erreur API : {exc}"
        )

    return redirect("dashboard")

@login_required
@login_required
def update_weather(request):

    data = get_weather()

    source, _ = Source.objects.get_or_create(
        nom="OpenWeatherMap",
        defaults={
            "type": "API"
        }
    )

    temperature = Indicateur.objects.get(
        nom="temperature"
    )

    humidite = Indicateur.objects.get(
        nom="humidite"
    )

    Mesure.objects.create(
        indicateur=temperature,
        source=source,
        valeur=data["temperature"],
        date_mesure=timezone.now(),
        localisation="Nancy"
    )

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

@login_required
def update_trafic(request):

    data = get_trafic()

    source, _ = Source.objects.get_or_create(
        nom="Trafic Routier",
        defaults={
            "type": "API"
        }
    )

    trafic = Indicateur.objects.get(
        nom="trafic_routier"
    )

    Mesure.objects.create(
        indicateur=trafic,
        source=source,
        valeur=data["trafic_routier"],
        date_mesure=timezone.now(),
        localisation="Nancy"
    )

    messages.success(
        request,
        f"Trafic mis à jour : {data['trafic_routier']} véhicules/h"
    )

    return redirect("dashboard")


@login_required
def update_trafic(request):

    data = get_trafic()

    source, _ = Source.objects.get_or_create(
        nom="TomTom Traffic",
        defaults={
            "type": "API"
        }
    )

    trafic = Indicateur.objects.get(
        nom="trafic_routier"
    )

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

@login_required
def map_view(request):

    return render(
        request,
        "dashboard/map.html",
        {
            "tomtom_key": os.getenv(
                "TOMTOM_API_KEY"
            )
        }
    )



@login_required
def map_view(request):

    from dashboard.services.velostan import get_stations
    from dashboard.services.tomtom import get_trafic

    import json
    import os

    stations = get_stations()

    trafic = get_trafic()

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
    total_velos = sum(
        station["velos"]
        for station in stations
    )

    total_places_velos = sum(
        station["places"]
        for station in stations
    )   

    total_places_parkings = sum(
        parking["places"]
        for parking in parkings
    )
    

    return render(
        request,
        "dashboard/map.html",
        {
            "tomtom_key": os.getenv("TOMTOM_API_KEY"),
            "stations": stations,
            "stations_json": json.dumps(stations),
            "parkings_json": json.dumps(parkings),
            "trafic": trafic,
            "total_velos": total_velos,
            "total_places_velos": total_places_velos,
            "total_places_parkings": total_places_parkings,
        }
    )