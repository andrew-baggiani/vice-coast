# Vice Coast

An original third-person cartoon crime game that runs in a web browser, on a phone or a PC. No install, no build step. Just HTML, CSS and JavaScript on three.js.

You play Miko, who lost a yacht and now works for everybody. The city has a beach, a skyline, an Old Town, a port, a swamp with alligators, an airport and a pier with a coaster. One hit from anything makes a person explode into goo and stuffing. There is no blood.

## Play it
```
npm install
npm run dev
```
Open http://localhost:5173 in Chrome. Any static file server pointed at `site/` works too.

**Keyboard:** WASD and mouse, Shift sprint, Space jump (again in the air for spring boots, hold to glide), F enter or leave a car, E interact, left click shoot, right click lock on, 1 to 7 weapons and gadgets. In a car: Shift nitro, Space drift, C hop. In a helicopter: Space up, Shift down. Everything else is in Settings.
**Phone:** one thumb is enough. The left stick walks, sprints at the edge, and in a car it steers, drives and brakes. The right thumb looks, shoots, and has nitro, drift and hop. Tap a person to shoot them.

## What is in it
- 13 jobs with voiced scenes, plus an arena against seven AI rivals, taxi shifts, fishing, hoops, arcade cabinets, sunken treasure, stunt jumps, a coaster and a big wheel
- 610 doors, and every one of them opens: homes, hotels, offices, warehouses you can drive into, garages with cars in them, a mall, a packed arena, an airport with a sightseeing flight, a police station, and banks with a vault to crack
- Street events every minute or so: a cash van to crack open, a race, a robber who needs a driver, a purse thief
- People you can talk to, insult, rob or hold up
- Police that rely on witnesses, search where they last saw you, box you in, and use roadblocks, spike strips and a helicopter. Lose them by hiding, changing clothes, swapping cars or driving into a garage for a respray
- A magnet that picks up cars and people and throws them, sticky gum bombs, spring boots, and an umbrella to glide on
- Two helicopters to fly, and to jump out of
- Nitro, drift boosts, car hops, flips and near misses that build a mayhem combo
- Eight vehicles with sprung wheels, gears, burnouts, doors that swing and bodywork that crumples, plus carjacking and a driver's seat view with working dials
- Day, night and weather; saves in the browser

## Working on it
Two AI agents share this repo with Andrew: Claude and Astra 6.3. Start with `AGENTS.md` (rules), then `HANDOFF.md` (how things are built) and `TASKS.md` (who is on what). Sources and licences are in `CREDITS.md`.
