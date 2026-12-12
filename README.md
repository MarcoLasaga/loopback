# LOOPBACK

A 2D pixel-art puzzle-platformer about a neighbourhood stuck at 11:47 PM, a missing friend, and your own
footsteps coming back to help you. Single-player, fully offline, Windows (also runs anywhere Python + Pygame run).

> You return to **Lowline** after four years. Juno, your oldest friend, has vanished. Fresh graffiti keeps appearing
> in places nobody remembers painting, and some of it describes things that haven't happened yet.
> Record your own movements, leave an **Echo** behind, and use up to three of them at once to open the way forward.

## 1. Install (no programming knowledge needed)

1. Install **Python 3.9 - 3.13** from <https://www.python.org/downloads/>.
   On the first installer screen tick **"Add python.exe to PATH"**.
2. Unzip `LOOPBACK_COMPLETE.zip` anywhere (e.g. your Desktop).
3. Double-click **`install_dependencies.bat`** (one time; downloads pygame, numpy and Pillow).
4. Double-click **`run_game.bat`** to play.

(`run_game.bat` will run the installer for you automatically if something is missing.)

Prefer a single `.exe`? See *Building the executable* below.

## 2. Controls

| Action | Key (rebindable in Settings) |
|---|---|
| Move left / right | **A** / **D** (arrow keys also work) |
| Jump (hold = higher) | **Space** (W / Up also work) |
| Interact (levers, panels, notes) | **E** |
| Start recording / finish recording and create an Echo | **R** |
| Remove the latest Echo (or cancel a recording) | **Backspace** |
| Reset the room | **T** |
| Pause | **Esc** |
| Fullscreen / FPS counter | **F11** / **F3** |

Menus: W/S or arrow keys, Enter/Space/E to select, A/D to change sliders, or use the mouse.

## 3. How the Echo mechanic works

* Press **R** to start recording. There is no timer - take as long as you like (hard cap 90 s).
* Press **R** again: the recording becomes an **Echo** and you are rewound to where the recording began.
* The Echo replays your exact path once (world-space positions are replayed, so it never drifts), then **holds**
  its final position. A held Echo keeps pressure plates down.
* Maximum **3 Echoes per room** (configurable per level). Trying to record a 4th shows a message - nothing is silently deleted.
* Echoes interact with the world like this:

| Object | You | Echo |
|---|---|---|
| Platforms, pressure plates, Echo panels, graffiti murals | yes | yes |
| Levers, collectibles, notes, the exit | yes | **no** |
| Hazards (sparks, rail spikes) | hurt | removed |

* Leaving or resetting a room clears its Echoes.

## 4. The 20 levels

| # | Level | Idea |
|---|---|---|
| **Chapter 1 - Familiar Streets** | | |
| 1 | Back in Lowline | Movement, jumping, first graffiti |
| 2 | The Shortcut | Your first Echo holds a plate |
| 3 | Old Habits | Echoes can climb |
| 4 | Across the Rooftops | Held plate raises a light bridge |
| 5 | The First Mark | Two plates, two Echoes; graffiti reacts to Echoes |
| **Chapter 2 - Painted Memories** | | |
| 6 | Under the Paint | Timed Echo panel; layered graffiti |
| 7 | Three Shadows | Mural lights up when three bodies stand in three marks |
| 8 | The Rooftop Signal | Plate-powered lift |
| 9 | What Was Left Behind | Echo switches off electric hazard; lever is player-only |
| 10 | The Wrong Message | Lever, gate, two plates, spike decoy |
| **Chapter 3 - After Hours** | | |
| 11 | Last Game | Door + timed panel + light bridge |
| 12 | The Closed Store | Three plates, three Echoes, one-way ledges |
| 13 | Below the Tracks | Two electric rails, two plates |
| 14 | 11:47 | Two doors held open, then a one-second window |
| 15 | No One Remembers | Mural zones on three heights |
| **Chapter 4 - The Last Wall** | | |
| 16 | The Other Side | Lift, lever, door, bridge |
| 17 | Familiar Faces | Serial doors, one-way ledge, three plates |
| 18 | Every Previous Step | Lift over live rails, door, last timed window |
| 19 | The Last Wall | Gate + three-zone mural (3 Echoes + you) |
| 20 | Loopback | The Echoes hold the exit open |

Each level also hides a keepsake (photo, note, sticker, fragment, item) and some have graffiti that only
reveals itself when an Echo walks past.

## 5. Settings and saves

* Settings: master / music / effects volume, fullscreen, window scale (1x-4x), pixel-perfect scaling, screen-shake toggle,
  full key rebinding. Everything applies immediately.
* Save data (progress, keepsakes, discovered graffiti, settings) lives in **`%APPDATA%\LOOPBACK\`**
  (`save.json`, `settings.json`). Writes are atomic with a `.bak` backup, so a crash cannot corrupt your save.
  To start over choose *New Game*, or delete that folder.
* If the game ever crashes, details are written to `%APPDATA%\LOOPBACK\crash.log`.

## 6. Building the executable (optional)

Double-click **`build_executable.bat`**. It installs PyInstaller and produces `dist\LOOPBACK\LOOPBACK.exe`.
Share the whole `dist\LOOPBACK` folder. (This script could not be run on Windows by the author; see BUILD_REPORT.md.)

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| "Python was not found" | Reinstall Python and tick **Add python.exe to PATH**, or use the Microsoft Store Python. |
| `pip` errors during install | Check your internet connection; run `install_dependencies.bat` again. |
| Window is too big for your screen | Settings -> Window scale, or press **F11** for fullscreen. |
| No sound | Check the volume sliders in Settings and your Windows output device. The game still runs silently without audio. |
| Game closes immediately | Run it from `run_game.bat` so the error stays visible, and read `%APPDATA%\LOOPBACK\crash.log`. |
| Controls feel wrong | Settings -> Controls lets you rebind every key. |

## 8. For developers

```
LOOPBACK/
  main.py                    entry point
  run_game.bat / install_dependencies.bat / build_executable.bat
  requirements.txt  pytest.ini  README.md  BUILD_REPORT.md  CHANGELOG.md
  game/        config, Game loop (fixed 60 Hz step, 480x270 virtual screen, scaling), Room (all rules),
               Level (state + rendering), collision, camera, particles, transitions,
               asset/audio/input/save managers, scene manager
  entities/    player, echo, platforms (solid/one-way/bridge/elevator), plate, switches + mural, doors,
               hazards, collectibles, interactables (notes, graffiti, triggers, exit)
  systems/     recording, echo manager, interaction + permissions, puzzle signals, graffiti reveal, dialogue
  scenes/      main menu, gameplay, pause, settings, level select, credits, ending
  ui/          typography, buttons/menus, HUD, dialogue box, paper notes, toasts, confirm dialogs
  assets/      characters (processed sprite sheets), environments (backdrops + tiles), graffiti, objects,
               ui, fonts, audio (music / sfx / ambient)
  data/        levels/level_01..20.json, story/story.json (all dialogue, lore, chapter cards, ending)
  tools/       sprite_processor, process_backgrounds, gen_art, gen_audio, build_levels, build_story,
               level_validator, asset_checker, solver_bot
  tests/       pytest suite (91 tests)
```

Useful commands (run from the game folder):

```
python tools/level_validator.py     # static validation of all 20 levels + story references
python tools/asset_checker.py       # every referenced asset exists
python tools/solver_bot.py          # bot plays every level's authored solution through the real game code
python -m pytest                    # full automated test suite
python tools/build_levels.py        # regenerate data/levels/*.json from the level authoring script
```

Design notes: physics runs at a fixed 60 Hz step independent of frame rate; Echoes replay recorded world-space
state (no input replay), so playback is bit-exact; the solver bot and the game share the same `Room` class.

## 9. Credits

Design / code / level and story writing / audio synthesis: Claude (Anthropic).
Character art (protagonist, Juno, Mika, Paolo, Rae, Tonton) and environment paintings were supplied by the player and
processed into the sprites and backdrops used in the game. Fonts: Anton, Comic Relief, Archivo Black (SIL Open Font
License) and DejaVu Sans Bold (free license).
