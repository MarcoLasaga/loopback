# Changelog

## 1.0.0 - first complete release
* 20 levels in 4 chapters, full story (dialogue, 30 lore entries, chapter cards, ending, credits).
* Echo system: toggle recording, deterministic world-space replay, 4-state lifecycle, 3-Echo limit, permissions table enforced in code.
* Puzzle objects: pressure plates, Echo panels (timed), levers (player-only), doors/gates (latching), light bridges, lifts, electric/spike hazards, murals with multi-zone activation.
* Graffiti system: echo-reactive, layered, needs-driven, proximity, interact-to-reveal; discoveries persist.
* Protagonist and neighbours processed from the supplied sprite sheets (checkerboard removed, outlined, palette-reduced, normalised).
* Menus, HUD, dialogue, paper notes, level select, pause, settings with key rebinding, fullscreen/scaling, atomic JSON saves.
* Procedurally synthesised music (6 tracks), 20 SFX, 5 ambient loops.
* Tools: sprite/background processors, art + audio generators, level validator, asset checker, physics-based solver bot.
* 91 automated tests, including a full 20-level playthrough through the real game scenes.
