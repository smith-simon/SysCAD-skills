CREATE TABLE fixture_units (name TEXT NOT NULL);
INSERT INTO fixture_units VALUES ('Feed'), ('Tank');

CREATE TABLE fixture_links (source TEXT NOT NULL, target TEXT NOT NULL);
INSERT INTO fixture_links VALUES ('Feed', 'Tank');

CREATE TABLE fixture_tags (name TEXT NOT NULL, value REAL NOT NULL);
INSERT INTO fixture_tags VALUES ('Feed.Flow', 10.0);
