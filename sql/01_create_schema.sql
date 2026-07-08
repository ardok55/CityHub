-- Schéma SQL PostgreSQL équivalent aux modèles Django principaux.
CREATE TABLE categories (
    id BIGSERIAL PRIMARY KEY,
    nom VARCHAR(100) UNIQUE NOT NULL,
    description TEXT DEFAULT ''
);

CREATE TABLE sources (
    id BIGSERIAL PRIMARY KEY,
    nom VARCHAR(150) UNIQUE NOT NULL,
    type VARCHAR(20) NOT NULL,
    description TEXT DEFAULT '',
    url VARCHAR(500) DEFAULT '',
    active BOOLEAN DEFAULT TRUE,
    date_creation TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE indicateurs (
    id BIGSERIAL PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    unite VARCHAR(50) NOT NULL,
    categorie_id BIGINT NOT NULL REFERENCES categories(id),
    seuil_alerte DOUBLE PRECISION,
    CONSTRAINT uq_indicateur_categorie UNIQUE(nom, categorie_id)
);

CREATE TABLE mesures (
    id BIGSERIAL PRIMARY KEY,
    indicateur_id BIGINT NOT NULL REFERENCES indicateurs(id) ON DELETE CASCADE,
    source_id BIGINT NOT NULL REFERENCES sources(id),
    valeur DOUBLE PRECISION NOT NULL,
    date_mesure TIMESTAMPTZ NOT NULL,
    localisation VARCHAR(150) DEFAULT '',
    meta JSONB DEFAULT '{}'::jsonb,
    date_insertion TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_mesure UNIQUE(indicateur_id, source_id, date_mesure, localisation)
);

CREATE TABLE alertes (
    id BIGSERIAL PRIMARY KEY,
    mesure_id BIGINT UNIQUE NOT NULL REFERENCES mesures(id) ON DELETE CASCADE,
    niveau VARCHAR(20) NOT NULL,
    message VARCHAR(255) NOT NULL,
    traitee BOOLEAN DEFAULT FALSE,
    date_creation TIMESTAMPTZ DEFAULT NOW()
);
