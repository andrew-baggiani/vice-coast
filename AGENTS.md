# No Lifeguard on Duty: rules for every agent (Astra and Claude)

The game was called Vice Coast until 28 December 2026. The town is Last Resort, Florida. Nothing on the screen, in a texture or in a spoken line may say "Vice" anything. The game must never use anybody's Claude usage or any other paid service while it runs (Andrew, 28 December 2026). The repository, the save key (`vicecoast1`) and file names keep the old name on purpose.

Read this, then `HANDOFF.md` (formats) and `TASKS.md` (who has what). They are the shared memory between agents. Chat history is not.

## Starting a session
1. `git pull` (or unpack the newest zip), then read the top entry of the log in `TASKS.md`.
2. Claim a task: put your name and `doing` on its row. Never edit files owned by another agent's `doing` task.
3. Work on a branch: `astra/<task>` or `claude/<task>`.

## Ending a session (this is what lets the other agent continue)
1. `npm test`, `npm run roads`, `npm run roll`, `npm run doors`, `npm run screens`, `npm run inputs`, `npm run sound`, `npm run venice`, `npm run leads`, `npm run gait`, `npm run falls`, `npm run meet`, `npm run crowd` and `npm run soak` must pass. `npm run shots` writes eight frames; look at them.
2. Set the task to `done` or `paused`. If paused, write the exact next step.
3. Add a log entry at the top of the log: date, agent, what changed, what is unfinished, anything surprising.
4. Commit everything, generated files included.

## Where the project lives
https://github.com/andrew-baggiani/vice-coast. `main` is the last version Andrew played; work happens on branches. Never commit keys, tokens or personal details: check whether the repo is public before every push. If an agent has no access, a zip with the full git history does the same job: unpack it beside yours and `git pull ../their-folder main`.

## Default ownership
| Area | Owner | Files |
|---|---|---|
| Character and vehicle models, scenery, textures, materials, lighting, posters | Astra | `gen/`, `blender/`, `folk/`, `autos.js`, `kit.js`, `render.js`, `art.js`, `street.js`, material blocks in `world.js` |
| Gameplay, physics, AI, jobs, cameras, screen, sound, saving, publishing | Claude | `main.js`, `player.js`, `vehicles.js`, `ai.js`, `combat.js`, `missions.js`, `story.js`, `script.js`, `cam.js`, `fun.js`, `halls.js`, `homes.js`, `places.js`, `shops.js`, `throng.js`, `north.js`, `ui.js`, `audio.js`, `state.js`, `css/`, `venice/` |
| Contracts (bones, part ids, surface ids, this file) | Both: change only with a log entry | `core.js`, `HANDOFF.md` |

Either agent may take any task. Ownership only decides who wins a conflict.

## Hard rules
- Original work only. No characters, logos, maps or names from existing games, films or brands. New third-party material must be CC0 or similarly free and goes in `CREDITS.md`. Two exceptions. Sound effects made in Andrew's ElevenLabs account may ship inside the game (`site/js/sfx/`), but never commit the loose recordings: their terms do not allow it. People from the OpenGame library may ship inside Andrew's private game, but **none of their files, changed or not, may be committed or put into a pull request, an issue or a release** (`folk/x_*`, `folk/guests.js`, `tex/p/x_*`, any downloaded `.glb`; see `gen/guests/README.md`).
- Whoever is shot falls and stays down. Nobody bursts, nothing colourful flies around (Andrew, 28 December). No blood, no gore. Weapons look real but belong to no real maker: no brand names, no markings.
- No build step and no minifying in `site/`. Plain ES modules, three.js pinned to 0.180.0 from jsDelivr.
- Everything must run on a phone. Budgets are in `HANDOFF.md`; stay under them.
- Everything shipped must work. No dead buttons, no placeholder screens.
- Keep the save key `vicecoast1` readable. Convert old saves, never drop them.
