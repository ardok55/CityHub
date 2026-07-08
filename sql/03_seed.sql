INSERT INTO categories(nom, description) VALUES
('environnement', 'Température, humidité, pollution'),
('mobilite', 'Trafic, vélos, transports'),
('equipements', 'Parkings, bibliothèques, piscines')
ON CONFLICT DO NOTHING;

INSERT INTO sources(nom, type, description) VALUES
('CSV test', 'CSV', 'Jeu de données fictif'),
('API OpenData exemple', 'API', 'Source API de démonstration')
ON CONFLICT DO NOTHING;
