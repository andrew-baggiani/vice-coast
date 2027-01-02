# No Lifeguard on Duty
*Swim at your own risk.*

An original open-world crime game that runs in a web browser, on a phone or a PC. No install, no build step. Just HTML, CSS and JavaScript on three.js. (Called Vice Coast until 28 December 2026; the repository, the save game and some file names still are.)

The place is **Last Resort, Florida**.

You play Miko, who lost a yacht and now works for everybody. Or be **Cal** or **Wren**: pick a face on the title screen, or change over any time under Menu, Style. The city has a beach, a skyline, an Old Town, a port, a swamp with alligators, an airport and a pier with a coaster. One hit is enough: whoever is shot drops the way a body does, and stays down. There is no blood.

There is a second place to go: **Venice, Florida**, with its real streets, shoreline, waterway and drawbridges. Pick it on the title screen or on the Map page.

## Play it
```
npm install
npm run dev
```
Open http://localhost:5173 in Chrome. Any static file server pointed at `site/` works too.

**Keyboard:** WASD and mouse, Shift sprint, Space jump (in a long fall it opens the parachute), F enter or leave a car, E interact, left click shoot, right click lock on, 1 to 8 weapons, hold Tab for the weapon wheel, Y say something, U be them, V first person, Backspace rewind. In a car: Shift nitro, Space drift, C hop. In a helicopter: Space up, Shift down. Everything else is in Settings.
On the water: Shift nitro, C hop, E to jump across to a boat beside you. **Phone:** one thumb is enough. The left stick walks, sprints at the edge, and in a car it steers, drives and brakes. The right thumb looks, shoots, and has nitro, drift and hop. Tap a person to shoot them.

## What is in it
- 13 jobs with voiced scenes, plus an arena against seven AI rivals, taxi shifts, fishing, hoops, arcade cabinets, sunken treasure, stunt jumps, a coaster and a big wheel
- 610 doors, and every one of them opens: homes, hotels, offices, warehouses you can drive into, garages with cars in them, a mall, a packed arena, an airport with a sightseeing flight, a police station, and banks with a vault to crack
- Venice, Florida, 3.6 by 4.8 km from the real street map: beach, fishing pier, main street, airport, more than 6,000 doors that open. Three drawbridges stop the traffic for tall boats and can be jumped. Boats run up and down the waterway: race past them, or pull alongside, jump across and take one. Five kinds of boat, from a jet ski to a 42-foot yacht. Forty fossil shark teeth along the waterline
- Three people to play as, with real eyes that blink and look around, and their own clothes to choose. The voiced jobs are Miko's, so he steps in for those and hands back afterwards
- Street events every minute or so: a cash van to crack open, a race, a robber who needs a driver, a purse thief
- People you can talk to, shake hands with, insult, rob or hold up. They walk in pairs, carry things, sit down, lean on walls, and fall, stumble and run the way people do
- Police that rely on witnesses, search where they last saw you, box you in, and use roadblocks, spike strips and a helicopter. Lose them by hiding, changing clothes, swapping cars or driving into a garage for a respray
- A pistol, SMG, pump shotgun, rifle and rocket launcher that look and handle like real ones, hand grenades, remote charges that stick to what you put them on, and a parachute
- **Harbor patrol:** get wanted on the water and police boats come after you, squeeze you in and string nets for your propeller. Jump the net, find the gap, or jump aboard and take their boat
- **Say anything to anybody** in your own words and they answer in character, remember it and act on it; call them up later; talk your way out of a ticket
- **Describe a job and play it:** it is written, cast and played with scenes, chases, choices and pay. Both run inside the game: no account, nothing sent anywhere
- **The Daily Sunburn:** what you really did, on the front page of the town's tabloid, with a photo taken while you did it. One picture, made to be sent to somebody
- **Beach flags instead of a wanted meter:** yellow, red, double red, double red and purple, hurricane warning. Go down and the sign tells you why nobody came
- **Be anybody** on the street: take over their body, name and voice, while the police go on looking for the old you
- **Rewind** the last ten seconds, even your own end
- A jetpack, first person, moon gravity, monster ramps you put down yourself, crowds, traffic, time and weather to order
- Two helicopters to fly, and to jump out of
- Nitro, drift boosts, car hops, flips and near misses that build a mayhem combo
- Eight vehicles with sprung wheels, gears, burnouts, doors that swing and bodywork that crumples, plus carjacking and a driver's seat view with working dials
- Day, night and weather; saves in the browser

## Working on it
Two AI agents share this repo with Andrew: Claude and Astra 6.3. Start with `AGENTS.md` (rules), then `HANDOFF.md` (how things are built) and `TASKS.md` (who is on what). Sources and licences are in `CREDITS.md`.
