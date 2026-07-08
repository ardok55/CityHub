# Architecture globale

```text
CSV massifs / APIs Open Data
          |
          v
Classes SourceCSV / SourceAPI
          |
          v
Services Django + validations + journalisation
          |
          v
PostgreSQL : sources, catégories, indicateurs, mesures, alertes
          |
          v
AnalyseurDeDonnees
          |
          v
Interface Django + Chart.js
```

## Justification

L'architecture sépare la récupération des données, leur normalisation, leur stockage et leur restitution. Cette séparation facilite l'ajout de nouvelles APIs et rend le projet plus simple à tester.
