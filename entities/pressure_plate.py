class Plate:
    kind = "plate"
    def __init__(self, d):
        self.id = d["id"]; self.x, self.y, self.w = d["x"], d["y"], d.get("w", 24)
        self.pressed = False; self.occupants = 0
    @property
    def trigger(self):
        return (self.x + 2, self.y - 5, self.w - 4, 8)
    def draw(self, surf, cam, assets, t):
        img = assets.object("plate_down" if self.pressed else "plate_up")
        surf.blit(img, (self.x - cam[0] + (self.w - 24) // 2, self.y - 5 - cam[1]))
