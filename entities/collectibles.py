import math


class Collectible:
    """Player-only pickup that unlocks a lore entry (photo, note, sticker, fragment, item)."""
    kind = "collectible"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y = d["x"], d["y"]; self.ctype = d.get("kind", "note"); self.lore = d.get("lore", self.id)
        self.taken = False
    @property
    def rect(self): return (self.x - 7, self.y - 12, 14, 14)
    def draw(self, surf, cam, assets, t):
        if self.taken: return
        bob = math.sin(t * 3 + self.x * 0.05) * 1.5
        img = assets.object("coll_" + self.ctype)
        surf.blit(img, (self.x - img.get_width() // 2 - cam[0], self.y - img.get_height() - cam[1] + bob))
