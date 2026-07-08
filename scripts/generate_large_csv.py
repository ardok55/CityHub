"""Générateur de CSV massif pour tester les performances d'import.

Exemple : python scripts/generate_large_csv.py --rows 200000 --output data/test.csv
"""
import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

INDICATEURS = [
    ('temperature', '°C', 'environnement'),
    ('humidite', '%', 'environnement'),
    ('trafic_routier', 'vehicules/h', 'mobilite'),
    ('occupation_parking', '%', 'equipements'),
]

parser = argparse.ArgumentParser()
parser.add_argument('--rows', type=int, default=10000)
parser.add_argument('--output', required=True)
args = parser.parse_args()

Path(args.output).parent.mkdir(parents=True, exist_ok=True)
debut = datetime.now() - timedelta(days=365)

with open(args.output, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['date_mesure', 'indicateur', 'valeur', 'unite', 'localisation', 'categorie'])
    for i in range(args.rows):
        nom, unite, categorie = random.choice(INDICATEURS)
        date = debut + timedelta(minutes=i)
        valeur = round(random.uniform(0, 100), 2)
        writer.writerow([date.isoformat(), nom, valeur, unite, 'Nancy', categorie])
print(f'CSV généré : {args.output}')
