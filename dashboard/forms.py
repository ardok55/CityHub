"""Formulaires Django de l'application."""
from django import forms

class CSVUploadForm(forms.Form):
    """Upload CSV avec source et catégorie associées."""
    fichier = forms.FileField(help_text='CSV attendu : date_mesure, indicateur, valeur, unite, localisation')
    source_nom = forms.CharField(max_length=150)
    categorie_nom = forms.CharField(max_length=100)
