"""Administration Django : utile pour gérer les référentiels et contrôler les imports."""
from django.contrib import admin
from .models import Alerte, Categorie, ImportJournal, Indicateur, Mesure, Source

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    search_fields = ['nom']

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type', 'active']
    list_filter = ['type', 'active']
    search_fields = ['nom', 'description']

@admin.register(Indicateur)
class IndicateurAdmin(admin.ModelAdmin):
    list_display = ['nom', 'unite', 'categorie', 'seuil_alerte']
    list_filter = ['categorie']
    search_fields = ['nom']

@admin.register(Mesure)
class MesureAdmin(admin.ModelAdmin):
    list_display = ['indicateur', 'source', 'valeur', 'date_mesure', 'localisation']
    list_filter = ['indicateur__categorie', 'source']
    search_fields = ['indicateur__nom', 'localisation']
    date_hierarchy = 'date_mesure'

@admin.register(Alerte)
class AlerteAdmin(admin.ModelAdmin):
    list_display = ['niveau', 'message', 'traitee', 'date_creation']
    list_filter = ['niveau', 'traitee']

@admin.register(ImportJournal)
class ImportJournalAdmin(admin.ModelAdmin):
    list_display = ['fichier', 'source', 'statut', 'lignes_lues', 'lignes_importees', 'lignes_rejetees', 'date_debut']
    list_filter = ['statut', 'source']
