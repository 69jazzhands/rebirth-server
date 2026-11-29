# Rebirth game server

Runs everything online for Rebirth: accounts, friend codes, friends across phones, PC, Steam, Epic and
console browsers, invites, the shared city and private games. It also hosts the game itself at your
address, so anyone can play in a browser.

**Cost: $0** on Oracle Cloud Always Free, with a free DuckDNS address.

## Set up a server by pasting one script (no terminal needed)

**1. Get a free address.** Sign in at **duckdns.org** and add a name, for example `rebirth-game`.
Copy your **token** from the top of the page.

**2. Create the server in Oracle.** Go to **Compute > Instances > Create instance**.
- **Image:** Ubuntu 24.04.
- **Shape:** Ampere VM.Standard.A1.Flex, 2 OCPUs and 12 GB. If there's no capacity, use VM.Standard.E2.1.Micro.
- **SSH keys:** Save private key, so you can log in later if needed.
- **Show advanced options > Management > Initialization script:** choose **Paste cloud-init script** and paste all of
  [`oracle-init.sh`](oracle-init.sh). Change `DUCKDNS_NAME` and `DUCKDNS_TOKEN` at the top to your own.
- Tap **Create**.

**3. Open the web ports.** On the instance page, open **Subnet > Security List > Add Ingress Rules**:
source `0.0.0.0/0`, TCP, destination ports `80,443`.

**4. Wait about 10 minutes**, then open `https://rebirth-game.duckdns.org` (use your own name).
The game should load and say *Online: connected* in the menu.

**5. Point the apps at it.** In the Android app, iPhone app or PC version, enter the address under
**MENU > Game server**.

### If it doesn't load
- Check that step 3 is done. It's the most common miss.
- Log in with your saved key and read the install log: `sudo tail -50 /var/log/rebirth-install.log`
- Server log: `journalctl -u rebirth -n 100`

## Setup by hand
```
sudo bash setup.sh your-name.duckdns.org
```
Run this inside a copy of this repo. Running it again updates the server; players and friends are kept.

## Steam and Epic keys (only when you publish there)
Edit `/opt/rebirth/data/rebirth.yml` (the `env` lines), then run `sudo systemctl restart rebirth`.
- **Steam:** `STEAM_PUBLISHER_KEY` (Steamworks > Users & Permissions > Manage Groups) and `STEAM_APP_ID`.
- **Epic:** `EPIC_CLIENT_ID`, `EPIC_CLIENT_SECRET` and `EPIC_DEPLOYMENT_ID` from the Epic Developer Portal.

## What's inside
- `setup.sh` installs PostgreSQL, the Nakama server (`bin/`, built from Nakama 3.42) and Caddy for HTTPS, and
  creates its own security keys.
- `data/modules/index.js` holds Rebirth's server rules: invites, and Steam and Epic sign-in checks.
- `www/` is the game.


## Encrypted content

Some game content is stored encrypted in `data/modules/index.js` and only runs on a server that has the matching key.
Put it in `/opt/rebirth/data/rebirth.yml` under `runtime > env` as `- "SECRETS_KEY=<32 characters>"`, then `sudo systemctl restart rebirth`.
Without the key the server runs normally and that content is simply off.

## Rooms and Sentinel (anti-cheat)

Every shared city runs on the server as a room (`rebirth_room`); players find it through the `room` RPC.
With `SECRETS_KEY` set, each room also runs Sentinel, which is part of the encrypted content:

- **Everyone:** movement limits on foot and in cars (speed and teleport checks, with slack for lag and respawns).
- **PvP test rooms** (switched on from MENU by the player running the zombies): fog of war (you only receive enemies you could know about), secret aim watermarks in enemy positions, hidden phantom players that only cheats can see, and server-checked hits.

A cheater is removed from the room and blocked from online play for 24 hours. Every review and removal is saved in server-only storage
(collection `sentinel`, readable in the Nakama console) and logged as `Sentinel review:` / `Sentinel enforce:` in `journalctl -u rebirth`.
To lift a block early, delete that player's `sentinel` / `ban` object in the console's Storage page.

## Map data

The game's city is real downtown Denver from OpenStreetMap, © OpenStreetMap contributors, available under the Open Database License (openstreetmap.org/copyright). See tools/osm to rebuild it.
