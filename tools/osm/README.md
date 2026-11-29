# Real Denver from OpenStreetMap

The game's city (`content/world/denver-osm.js`) is built from OpenStreetMap data, © OpenStreetMap contributors, ODbL.

1. `python3 fetch.py` downloads a 1.8 km square of downtown Denver (centre 39.7458, -104.9922) in 36 tiles from the OSM API.
2. `python3 convert.py` turns it into `denver-osm.json`: roads (width, class, name, one-way), building outlines with heights,
   parks, parking lots, plazas, water, rail lines, street trees and landmark positions, in decimetres from the centre (x east, z south).
3. Wrap it as `Rebirth.content.osm = {...};` in `content/world/denver-osm.js`.

To move or grow the map, change `LAT0`, `LON0` and `HALF` in both scripts. After any map change the server's hidden content
(the anti-cheat wall grid and the radio puzzle's street corners) must be rebuilt from the private kit.
