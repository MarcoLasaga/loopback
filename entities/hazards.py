import pygame


class Hazard:
    """Static dangerous area (electric arcs / rail spikes). Affects player AND echoes.
    `off_when` lists signals that, when satisfied, switch the hazard off."""
    kind = "hazard"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y, self.w, self.h = d["x"], d["y"], d["w"], d["h"]
        self.style = d.get("style", "spark"); self.off_when = d.get("off_when", []); self.mode = d.get("mode", "all")
        self.off = False
    @property
    def rect(self): return (self.x + 1, self.y + 2, self.w - 2, self.h - 2)
    def draw(self, surf, cam, assets, t):
        if self.style == "spikes":
            img = assets.object("spikes")
            for xx in range(0, self.w, 16):
                surf.blit(img, (self.x + xx - cam[0], self.y + self.h - 10 - cam[1]))
            return
        img = assets.object(f"spark_{int(t * 10) % 2}")
        for xx in range(0, self.w, 16):
            if self.off:
                surf.blit(assets.tinted("spark_off", img, (70, 70, 90), 140), (self.x + xx - cam[0], self.y + self.h - 16 - cam[1]))
            else:
                surf.blit(img, (self.x + xx - cam[0], self.y + self.h - 16 - cam[1]))
