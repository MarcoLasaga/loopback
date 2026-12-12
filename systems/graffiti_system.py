"""Graffiti reveal logic: faded paint that responds to Echoes, murals, and the player."""
import math
from .puzzle_system import satisfied


class GraffitiSystem:
    def update(self, level, player, echoes, assets, events):
        for g in level.graffiti:
            r = g.reveal; typ = r.get("type", "always")
            w, h = g.size(assets); cx, cy = g.x + w / 2, g.y + h / 2
            if typ == "echo_near":
                rad = r.get("radius", 56)
                near = any(e.alive and math.hypot(e.cx - cx, e.cy - cy) < rad for e in echoes)
                g.revealed = near or (g.revealed and r.get("latch", True))
            elif typ == "player_near":
                near = math.hypot(player.cx - cx, player.cy - cy) < r.get("radius", 48)
                g.revealed = near or (g.revealed and r.get("latch", True))
            elif typ == "needs":
                sat = satisfied(level.signals, r.get("ids", []), r.get("mode", "all"))
                g.revealed = sat or (g.revealed and r.get("latch", True))
            if g.revealed and not g.discovered and typ != "always":
                g.discovered = True
                events.append(("discover", g.id))
            elif typ == "always" and not g.discovered and math.hypot(player.cx - cx, player.cy - cy) < 40 and g.lore:
                g.discovered = True
                events.append(("discover", g.id))
