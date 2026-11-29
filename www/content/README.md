# Game content

Everything the game is made of, sorted by kind. Each file starts with a comment that explains its fields.

- **items/**
  - weapons.js: guns and melee weapons
  - shop.js: trader supplies
  - loot.js: zombie drops and rarity
- **zombies/types.js:** every zombie type
- **characters/characters.js:** the 3D people used for each role
- **radio/stations.js:** every radio station: Eyes in the Sky, the music stations, the survivor CB and the shortwave bands (what each host says, and the words song titles are made from)
- **world/**
  - denver-osm.js: real downtown Denver from OpenStreetMap: streets, building outlines and heights, parks, lots, rail and trees (© OpenStreetMap contributors, ODbL)
  - streets.js: street names and diagonals (the old 240 m city, still there with ?grid=1)
  - landmarks.js: where landmark buildings stand
  - buildings/: one file per landmark building
  - room-plans.js: the buildings you can enter: each type's floors, rooms and what goes in every room
  - building-themes.js: loot tables (and signs) for each kind of open building
  - furniture.js: furniture pieces
  - props.js: scanned street props

See ../MODDING.md to add your own content as a mod.
