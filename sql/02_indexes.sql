-- Index utiles pour les filtres par période, source et indicateur.
CREATE INDEX idx_mesures_date ON mesures(date_mesure);
CREATE INDEX idx_mesures_indicateur_date ON mesures(indicateur_id, date_mesure);
CREATE INDEX idx_mesures_source_date ON mesures(source_id, date_mesure);
CREATE INDEX idx_indicateurs_categorie ON indicateurs(categorie_id);
