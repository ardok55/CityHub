"""Classes orientées objet pour les sources de données.

Elles illustrent l'héritage demandé : SourceCSV et SourceAPI héritent de la
classe abstraite SourceDeDonnees. Chaque source sait récupérer et normaliser ses
données, mais l'enregistrement en base est centralisé pour éviter la duplication.

Gestion des sources de données CityDataHub.

Ce module implémente l'architecture d'acquisition des données
du projet CityDataHub.

Objectifs :
    - uniformiser les imports de données ;
    - gérer les fichiers CSV ;
    - gérer les APIs Open Data ;
    - normaliser les données ;
    - enregistrer les mesures ;
    - générer les alertes.

Toutes les sources utilisent :
    - récupération des données brutes ;
    - normalisation ;
    - enregistrement en base ;
    - gestion des alertes.

Cette architecture permet d'ajouter facilement
de nouvelles sources de données sans modifier
le reste de l'application.

"""

from __future__ import annotations
from abc import ABC, abstractmethod
import csv
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterable, List, Optional

import requests
from dateutil import parser as date_parser
from django.db import IntegrityError, transaction
from django.utils import timezone

from dashboard.models import Alerte, Categorie, ImportJournal, Indicateur, Mesure, Source

"""
Représente une donnée métier après normalisation.

Quel que soit le format d'origine
(CSV, API REST, Open Data, etc.),

toutes les données sont converties
vers cette structure commune.

Cela simplifie fortement les traitements
et l'enregistrement en base.
"""


@dataclass
class LigneNormalisee:
    """Format commun utilisé après normalisation d'un CSV ou d'une API."""
    date_mesure: datetime
    indicateur: str
    valeur: float
    unite: str
    categorie: str
    localisation: str = ''
    meta: Optional[Dict] = None

"""
Classe abstraite représentant une source de données.

Cette classe définit les méthodes que chaque source
doit obligatoirement implémenter :

    - recuperer()
    - normaliser()

Elle sert de contrat commun aux différentes sources.

Cette approche respecte les principes de programmation
orientée objet et d'héritage demandés dans le projet.
"""


class SourceDeDonnees(ABC):
    """Classe abstraite : contrat commun à toutes les sources."""

    def __init__(self, nom: str, categorie_defaut: str = 'general'):
        self.nom = nom
        self.categorie_defaut = categorie_defaut

    @abstractmethod
    def recuperer(self) -> Iterable[Dict]:
        """Récupère des données brutes depuis une source externe."""
        raise NotImplementedError

    @abstractmethod
    def normaliser(self, ligne: Dict) -> LigneNormalisee:
        """Convertit une ligne brute en LigneNormalisee."""
        raise NotImplementedError

    def sauvegarder(self, source_type: str, lignes: Iterable[LigneNormalisee], utilisateur=None, fichier='') -> ImportJournal:
        """Insère les lignes en base et crée les alertes si seuil dépassé.

        La transaction permet de sécuriser la cohérence des écritures. Les doublons
        sont ignorés grâce à la contrainte d'unicité du modèle Mesure.
        """
        source, _ = Source.objects.get_or_create(nom=self.nom, defaults={'type': source_type})
        journal = ImportJournal.objects.create(fichier=fichier, source=source, utilisateur=utilisateur)
        try:
            with transaction.atomic():
                for item in lignes:
                    journal.lignes_lues += 1
                    categorie, _ = Categorie.objects.get_or_create(nom=item.categorie or self.categorie_defaut)
                    indicateur, _ = Indicateur.objects.get_or_create(
                        nom=item.indicateur,
                        categorie=categorie,
                        defaults={'unite': item.unite}
                    )
                    try:
                        mesure = Mesure.objects.create(
                            indicateur=indicateur,
                            source=source,
                            valeur=item.valeur,
                            date_mesure=item.date_mesure,
                            localisation=item.localisation,
                            meta=item.meta or {},
                        )
                        journal.lignes_importees += 1
                        self._creer_alerte_si_necessaire(mesure)
                    except IntegrityError:
                        # Doublon : on le rejette sans bloquer tout l'import.
                        journal.lignes_rejetees += 1
                journal.statut = 'TERMINE'
        except Exception as exc:
            journal.statut = 'ERREUR'
            journal.message = str(exc)
        finally:
            journal.date_fin = timezone.now()
            journal.save()
        return journal

    def _creer_alerte_si_necessaire(self, mesure: Mesure) -> None:
        """Crée une alerte si la valeur dépasse le seuil configuré sur l'indicateur."""
        seuil = mesure.indicateur.seuil_alerte
        if seuil is not None and mesure.valeur > seuil:
            Alerte.objects.create(
                mesure=mesure,
                niveau='CRITICAL',
                message=f'{mesure.indicateur.nom} dépasse le seuil {seuil} {mesure.indicateur.unite}'
            )


class SourceCSV(SourceDeDonnees):
    """Source basée sur un fichier CSV potentiellement volumineux.

    Le fichier est lu ligne par ligne pour éviter de charger plusieurs centaines de
    milliers de lignes en mémoire.
    """

    def __init__(self, chemin_fichier: str, nom: str, categorie_defaut: str):
        super().__init__(nom, categorie_defaut)
        self.chemin_fichier = chemin_fichier

    def recuperer(self) -> Iterable[Dict]:
        with open(self.chemin_fichier, newline='', encoding='utf-8') as csvfile:
            lecteur = csv.DictReader(csvfile)
            champs_obligatoires = {'date_mesure', 'indicateur', 'valeur', 'unite'}
            if not champs_obligatoires.issubset(set(lecteur.fieldnames or [])):
                raise ValueError(f'Colonnes obligatoires manquantes : {champs_obligatoires}')
            for ligne in lecteur:
                yield ligne

    def normaliser(self, ligne: Dict) -> LigneNormalisee:
        return LigneNormalisee(
            date_mesure=date_parser.parse(ligne['date_mesure']),
            indicateur=ligne['indicateur'].strip(),
            valeur=float(str(ligne['valeur']).replace(',', '.')),
            unite=ligne['unite'].strip(),
            categorie=ligne.get('categorie') or self.categorie_defaut,
            localisation=ligne.get('localisation', '').strip(),
            meta={'origine': 'csv'}
        )

    def importer(self, utilisateur=None) -> ImportJournal:
        lignes = (self.normaliser(ligne) for ligne in self.recuperer())
        return self.sauvegarder('CSV', lignes, utilisateur=utilisateur, fichier=self.chemin_fichier)


class SourceAPI(SourceDeDonnees):
    """Source générique basée sur une API HTTP JSON."""

    def __init__(self, nom: str, url: str, mapping: Dict[str, str], categorie_defaut: str = 'api'):
        super().__init__(nom, categorie_defaut)
        self.url = url
        self.mapping = mapping

    def recuperer(self) -> Iterable[Dict]:
        reponse = requests.get(self.url, timeout=20)
        reponse.raise_for_status()
        payload = reponse.json()
        # On accepte soit une liste, soit un objet contenant une clé "results".
        if isinstance(payload, dict):
            return payload.get('results', payload.get('data', []))
        return payload

    def normaliser(self, ligne: Dict) -> LigneNormalisee:
        """Mapping configurable afin d'intégrer facilement de nouvelles APIs."""
        return LigneNormalisee(
            date_mesure=date_parser.parse(str(ligne[self.mapping['date_mesure']])),
            indicateur=self.mapping.get('indicateur_nom', 'indicateur_api'),
            valeur=float(ligne[self.mapping['valeur']]),
            unite=self.mapping.get('unite', ''),
            categorie=self.categorie_defaut,
            localisation=str(ligne.get(self.mapping.get('localisation', ''), '')),
            meta={'origine': 'api', 'url': self.url}
        )

    def importer(self, utilisateur=None) -> ImportJournal:
        lignes = (self.normaliser(ligne) for ligne in self.recuperer())
        return self.sauvegarder('API', lignes, utilisateur=utilisateur, fichier=self.url)
