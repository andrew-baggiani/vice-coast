# Vice Coast

An original third-person cartoon crime game that runs in a web browser, on a phone or a PC. No install, no build step. Just HTML, CSS and JavaScript on three.js.

You play Miko, who lost a yacht and now works for everybody. The city has a beach, a skyline, an Old Town, a port, a swamp with alligators, an airport and a pier with a coaster. One hit from anything makes a person explode into goo and stuffing. There is no blood.

## Play it
```
npm install
npm run dev
```
Open http://localhost:5173 in Chrome. Any static file server pointed at `site/` works too.

**Keyboard:** WASD and mouse, Shift sprint, Space jump, vault or climb, F enter or leave a car, E interact, left click shoot, right click lock on, O photo mode. Everything else is in Settings.
**Phone:** left thumb moves, right thumb looks, tap a person to shoot them, hold Fire to lock on.

## What is in it
- 13 jobs with voiced scenes, plus an arena against seven AI rivals, taxi shifts, fishing, hoops, arcade cabinets, sunken treasure, stunt jumps, a coaster and a big wheel
- Shops you can walk into, buy from and rob, people you can talk to, insult or hold up
- Seven vehicles with sprung wheels, gears, burnouts and bodywork that crumples, plus carjacking
- Day, night and weather; saves in the browser

## Working on it
Two AI agents share this repo with Andrew: Claude and Astra 6.3. Start with `AGENTS.md` (rules), then `HANDOFF.md` (how things are built) and `TASKS.md` (who is on what). Sources and licences are in `CREDITS.md`.
