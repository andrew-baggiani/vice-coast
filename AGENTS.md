# Vice Coast: rules for every agent (Astra and Claude)

Read this, then `HANDOFF.md` (formats) and `TASKS.md` (who has what). They are the shared memory between agents. Chat history is not.

## Starting a session
1. `git pull` (or unpack the newest zip), then read the top entry of the log in `TASKS.md`.
2. Claim a task: put your name and `doing` on its row. Never edit files owned by another agent's `doing` task.
3. Work on a branch: `astra/<task>` or `claude/<task>`.

## Ending a session (this is what lets the other agent continue)
1. `npm test` must print PASS for every mission, and `npm run roads` must pass. `npm run shots` writes eight frames; look at them.
2. Set the task to `done` or `paused`. If paused, write the exact next step.
3. Add a log entry at the top of the log: date, agent, what changed, what is unfinished, anything surprising.
4. Commit everything, generated files included.

## Merging without a shared remote
Until there is a GitHub repo, work travels as zips that contain the full git history. Unpack the other agent's zip beside yours and run `git pull ../their-folder main` (or their branch name).

## Default ownership
| Area | Owner | Files |
|---|---|---|
| Character and vehicle models, scenery kits, textures, materials, lighting, cinematics | Astra | `gen/`, `blender/`, `site/js/kit.js`, `people.js`, `autos.js`, `render.js`, material blocks in `world.js` and `chars.js` |
| Gameplay, physics, AI, missions, HUD, audio, saving, publishing | Claude | `main.js`, `player.js`, `vehicles.js`, `ai.js`, `missions.js`, `ui.js`, `audio.js`, `state.js`, `css/` |
| Contracts (bones, part ids, material ids, this file) | Both: change only with a log entry | `core.js`, `HANDOFF.md` |

Either agent may take any task. Ownership only decides who wins a conflict.

## Hard rules
- Original work only. No characters, logos, maps or names from existing games, films or brands.
- No build step and no minifying in `site/`. Plain ES modules, three.js pinned to 0.180.0 from jsDelivr.
- Everything must run on a phone. Budgets are in `HANDOFF.md`.
- Everything shipped must work. No dead buttons, no placeholder screens.
- Keep the save key `vicecoast1` readable. Convert old saves, never drop them.
