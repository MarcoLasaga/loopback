"""Authoring script for the 20 LOOPBACK levels -> data/levels/level_NN.json.
Geometry is hand-placed here (platforms, plates, doors, graffiti...). Each level carries a `plan` that the
automated solver (tools/solver_bot.py) plays through the real game code to prove it is completable."""
import json, os

G = 238                      # ground surface height
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "levels")

CH_STYLE = {
    1: dict(tone=(150, 150, 178), sky=[(34, 28, 70), (150, 90, 112)], weather="rain", ambient={"rain": 0.9, "traffic": 0.35}),
    2: dict(tone=(176, 176, 190), sky=[(60, 90, 130), (190, 170, 160)], weather="none", ambient={"wind": 0.7, "traffic": 0.25}),
    3: dict(tone=(120, 128, 158), sky=[(8, 10, 26), (34, 30, 66)], weather="none", ambient={"hum": 0.5, "drip": 0.6}),
    4: dict(tone=(138, 134, 176), sky=[(18, 14, 44), (84, 52, 100)], weather="none", ambient={"wind": 0.6}),
}


class Lvl:
    def __init__(self, lid, ch, name, bg, w, objective, style="concrete", **over):
        st = dict(CH_STYLE[ch]); st.update(over)
        self.d = {"id": lid, "chapter": ch, "name": name, "bg": bg, "size": [w, 270], "style": style,
                  "objective": objective, "tone": list(st["tone"]), "sky": [list(c) for c in st["sky"]],
                  "weather": st["weather"], "ambient": st["ambient"], "spawn": [40, G], "max_echoes": 3,
                  "solids": [], "oneways": [], "plates": [], "doors": [], "bridges": [], "elevators": [],
                  "eswitches": [], "switches": [], "murals": [], "hazards": [], "collectibles": [], "notes": [],
                  "props": [], "graffiti": [], "triggers": [], "tips": [], "figures": [], "plan": []}
        if "skyline" in st: self.d["skyline"] = list(st["skyline"])
    # geometry ---------------------------------------------------------
    def floor(self, x0, x1, y=G): self.d["solids"].append([x0, y, x1 - x0, 270 - y]); return self
    def block(self, x, y, w, h, style=None):
        self.d["solids"].append([x, y, w, h] + ([style] if style else [])); return self
    def plat(self, x, y, w, h=10, style=None): return self.block(x, y, w, h, style)
    def ow(self, x, y, w): self.d["oneways"].append([x, y, w]); return self
    # puzzle -----------------------------------------------------------
    def plate(self, i, x, y=G, w=24): self.d["plates"].append({"id": i, "x": x, "y": y, "w": w}); return self
    def door(self, i, x, y, h, needs, w=16, latch=False, mode="all", style="door"):
        self.d["doors"].append({"id": i, "x": x, "y": y, "w": w, "h": h, "needs": needs, "mode": mode, "latch": latch, "style": style}); return self
    def bridge(self, i, x, y, w, needs, time=0): self.d["bridges"].append({"id": i, "x": x, "y": y, "w": w, "needs": needs, "time": time}); return self
    def elev(self, i, x, y0, y1, needs, w=36): self.d["elevators"].append({"id": i, "x": x, "y0": y0, "y1": y1, "w": w, "needs": needs}); return self
    def eswitch(self, i, x, y=G, time=0): self.d["eswitches"].append({"id": i, "x": x, "y": y, "time": time}); return self
    def switch(self, i, x, y=G): self.d["switches"].append({"id": i, "x": x, "y": y}); return self
    def mural(self, i, zones, art, art_rev, x, y, latch=True):
        self.d["murals"].append({"id": i, "zones": zones, "art": art, "art_rev": art_rev, "x": x, "y": y, "latch": latch}); return self
    def hazard(self, i, x, y, w, h=16, off_when=None, style="spark"):
        self.d["hazards"].append({"id": i, "x": x, "y": y, "w": w, "h": h, "off_when": off_when or [], "style": style}); return self
    # story ------------------------------------------------------------
    def coll(self, i, x, y, kind): self.d["collectibles"].append({"id": i, "x": x, "y": y, "kind": kind, "lore": i}); return self
    def note(self, i, x, y, prop=None, lore=None): self.d["notes"].append({"id": i, "x": x, "y": y, "prop": prop, "lore": lore or i}); return self
    def prop(self, kind, x, y=G, front=False): self.d["props"].append({"kind": kind, "x": x, "y": y, "front": front}); return self
    def graf(self, i, art, x, y, reveal="always", lore=None, under=None, **kw):
        r = {"type": reveal}; r.update(kw)
        g = {"id": i, "art": art, "x": x, "y": y, "reveal": r}
        if lore: g["lore"] = lore
        if under: g["under"] = under
        self.d["graffiti"].append(g); return self
    def trig(self, x, y, w, h, key, once=True): self.d["triggers"].append({"x": x, "y": y, "w": w, "h": h, "dialogue": key, "once": once}); return self
    def tip(self, x0, x1, text): self.d["tips"].append({"x0": x0, "x1": x1, "text": text}); return self
    def fig(self, npc, x, y=G, **kw): self.d["figures"].append(dict(npc=npc, x=x, y=y, **kw)); return self
    def start(self, x, y=G, intro=None, outro=None):
        self.d["spawn"] = [x, y]
        if intro: self.d["intro"] = intro
        if outro: self.d["outro"] = outro
        return self
    def exit(self, x, y=G, needs=None): self.d["exit"] = {"x": x, "y": y, "needs": needs or []}; return self
    def plan(self, *toks): self.d["plan"] = [list(t) if isinstance(t, (list, tuple)) else [t] for t in toks]; return self


def deco(L, items):
    for k, x in items: L.prop(k, x)


R = "R"
def to(r): return ["to", r]
def wait(n): return ["wait", n]
E = ["e"]


def build_all():
    levels = []
    # ================= CHAPTER 1 : FAMILIAR STREETS =================
    L = Lvl(1, 1, "Back in Lowline", "ch1_alley_dusk", 720, "Make your way to the exit.")
    L.start(40, intro="intro_1", outro="outro_1").exit(680)
    L.floor(0, 480).floor(512, 720).block(208, 222, 32, 16).block(352, 206, 40, 32)
    deco(L, [("lamp", 60), ("bin", 150), ("crate", 270), ("lamp", 600), ("bin", 640)])
    L.note("n1_bench", 120, G, prop="bench")
    L.coll("c1", 372, 206, "photo")
    L.graf("g1_kite", "tag_kite", 300, 160, lore="g1_kite").graf("g1_low", "piece_lowline", 70, 120).graf("g1_late", "msg_late", 470, 130, faded=60)
    L.trig(285, 0, 40, 238, "kite_1")
    L.tip(0, 190, "{left} / {right}  move      {jump}  jump (hold for height)").tip(190, 460, "Jump onto crates.  {interact}  inspect things.").tip(460, 720, "Mind the gap.")
    L.plan(to("coll:c1"), to("exit"))
    levels.append(L)

    L = Lvl(2, 1, "The Shortcut", "ch1_diner", 720, "Get through the sealed door.")
    L.start(40, intro="intro_2", outro="outro_2").exit(680)
    L.floor(0, 720).door("d1", 400, 158, 80, ["p1"]).plate("p1", 200)
    deco(L, [("lamp", 90), ("bin", 330), ("lamp", 560), ("crate", 620)])
    L.coll("c2", 140, G, "note")
    L.graf("g2_kite", "piece_kite", 480, 110)
    L.tip(0, 190, "{record}  start recording.  Walk onto the plate and wait.").tip(190, 400, "{record} again  ends it. Your Echo repeats the walk and holds the plate.")
    L.plan(R, to("plate:p1"), wait(20), R, to("coll:c2"), to("exit"))
    levels.append(L)

    L = Lvl(3, 1, "Old Habits", "ch1_alley_dusk", 800, "Open the door from the rooftop ledge.", style="brick")
    L.start(40, intro="intro_3").exit(760)
    L.floor(0, 800).plat(90, 198, 56).plat(170, 160, 56).plat(250, 122, 72)
    L.plate("p1", 270, 122).door("d1", 560, 158, 80, ["p1"])
    L.coll("c3", 198, 160, "sticker")
    deco(L, [("lamp", 40), ("bin", 400), ("lamp", 520), ("crate", 650)])
    L.graf("g3_kite", "tag_kite_small", 520, 100)
    L.tip(0, 330, "Echoes can climb too. Record the climb.")
    L.plan(R, to("plate:p1"), wait(20), R, to("coll:c3"), to("exit"))
    levels.append(L)

    L = Lvl(4, 1, "Across the Rooftops", "ch1_rooftop", 960, "Cross the rooftops.", style="roof", sky=[(40, 34, 88), (230, 130, 110)], weather="none", ambient={"wind": 0.8})
    L.start(40, 200, intro=None).exit(930, 156)
    L.block(0, 200, 200, 70).block(236, 196, 150, 74).block(424, 176, 120, 94).block(640, 176, 200, 94).block(878, 156, 82, 114)
    L.plate("p1", 290, 196).bridge("b1", 544, 176, 96, ["p1"])
    L.coll("c4", 720, 176, "item")
    L.prop("ac", 120, 200).prop("ac", 500, 176).prop("ac", 780, 176)
    L.tip(0, 400, "The gap is too wide. A held plate raises a light bridge.")
    L.plan(R, to("plate:p1"), wait(20), R, to("coll:c4"), to("exit"))
    levels.append(L)

    L = Lvl(5, 1, "The First Mark", "ch1_diner", 800, "Two plates. One door.")
    L.start(40, intro="intro_5", outro="outro_5").exit(760)
    L.floor(0, 800).plat(260, 200, 80)
    L.plate("p1", 150).plate("p2", 288, 200).door("d1", 560, 158, 80, ["p1", "p2"])
    L.coll("c5", 470, G, "note")
    L.graf("g5_notyet", "msg_notyet", 380, 118, reveal="echo_near", lore="g5_notyet", radius=80, faded=90)
    deco(L, [("lamp", 70), ("bin", 210), ("lamp", 620)])
    L.tip(0, 400, "Each Echo holds one plate. Make two.").tip(400, 560, "Graffiti reacts to Echoes. Walk one past.")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, to("coll:c5"), to("exit"))
    levels.append(L)

    # ================= CHAPTER 2 : PAINTED MEMORIES =================
    L = Lvl(6, 2, "Under the Paint", "ch2_graffiti_day", 800, "Get through before the door closes.", style="brick")
    L.start(40, intro="intro_6").exit(700)
    L.floor(0, 800).eswitch("e1", 250, G, time=3.5).door("d1", 520, 158, 80, ["e1"])
    L.graf("g6_under", "piece_kite", 330, 118, reveal="echo_near", under="layer_old", lore="g6_under", radius=90)
    L.graf("g6_tag", "tag_kite_small", 120, 150)
    deco(L, [("lamp", 80), ("poster", 180), ("bin", 400), ("crate", 620)])
    L.tip(0, 400, "Echoes press panels ({interact}) too. This one stays on for only a few seconds.")
    L.plan(R, to("eswitch:e1"), wait(120), E, R, to("exit"))
    levels.append(L)

    L = Lvl(7, 2, "Three Shadows", "ch2_graffiti_wall", 960, "Fill all three marks at once.", style="brick")
    L.start(40, outro=None).exit(900)
    L.floor(0, 960)
    L.mural("m1", [[330, G, 24], [390, G, 24], [450, G, 24]], "mural_three", "mural_three_rev", 340, 120)
    L.door("d1", 620, 158, 80, ["m1"], latch=True)
    L.coll("c7", 820, G, "photo")
    L.trig(600, 0, 40, 238, "outro_7")
    deco(L, [("lamp", 60), ("bin", 250), ("lamp", 560), ("crate", 760)])
    L.tip(0, 320, "Three marks, three bodies. Echoes count.")
    L.plan(R, to("zone:m1:0"), wait(20), R, R, to("zone:m1:1"), wait(20), R, to("zone:m1:2"), wait(30), to("coll:c7"), to("exit"))
    levels.append(L)

    L = Lvl(8, 2, "The Rooftop Signal", "ch1_rooftop", 960, "Power the lift (plate), ride it up, cross the roofs.", style="roof",
            sky=[(18, 20, 52), (120, 70, 100)], tone=(150, 150, 190))
    L.start(40, intro="intro_8").exit(920, 150)
    L.floor(0, 300).block(300, 262, 36, 8)
    L.block(336, 118, 184, 152).block(572, 150, 200, 120).plat(610, 110, 60).block(820, 150, 140, 120)
    L.plate("p1", 140).elev("el1", 300, G, 118, ["p1"])
    L.coll("c8", 640, 110, "note")
    L.graf("g8_iseeyou", "msg_iseeyou", 350, 50, reveal="needs", lore="g8_iseeyou", ids=["p1"], latch=True)
    L.prop("lamp", 60).prop("ac", 400, 118).prop("ac", 700, 150)
    L.tip(0, 290, "A held plate powers the lift.")
    L.plan(R, to("plate:p1"), wait(20), R, to("coll:c8"), to("exit"))
    levels.append(L)

    L = Lvl(9, 2, "What Was Left Behind", "ch2_neon_alley", 800, "Shut off the sparks.", style="metal", tone=(140, 140, 170))
    L.start(40, intro="intro_9").exit(740)
    L.floor(0, 800).block(340, 170, 140, 16)
    L.hazard("h1", 360, 222, 96, off_when=["p1"]).plate("p1", 140)
    L.switch("s1", 540).door("d1", 640, 158, 80, ["s1"], style="gate")
    L.coll("c9", 590, G, "item")
    L.note("n9_shop", 220, G, prop="vending")
    deco(L, [("lamp", 80), ("bin", 300), ("lamp", 600), ("crate", 700)])
    L.tip(0, 330, "Echoes hold plates. Levers ({interact}) are for you alone.")
    L.plan(R, to("plate:p1"), wait(20), R, to("switch:s1"), E, to("coll:c9"), to("exit"))
    levels.append(L)

    L = Lvl(10, 2, "The Wrong Message", "ch2_graffiti_wall", 960, "Believe the walls, not the arrows.", style="brick", tone=(160, 160, 182))
    L.start(40, intro="intro_10", outro="outro_10").exit(900)
    L.floor(0, 960).switch("s1", 100).door("g1", 180, 158, 80, ["s1"], style="gate")
    L.plat(240, 198, 56).plat(320, 160, 70)
    L.plate("p2", 340, 160).plate("p1", 450).door("d1", 620, 158, 80, ["p1", "p2"])
    L.hazard("h1", 700, 222, 80, style="spikes").plat(690, 202, 40).plat(750, 202, 40)
    L.coll("c10", 270, 198, "sticker")
    L.graf("g10_late", "msg_late", 450, 90, lore="g10_late")
    L.graf("g10_arrow", "msg_comeback", 780, 110, faded=100)
    deco(L, [("lamp", 70), ("poster", 400), ("bin", 570), ("crate", 860)])
    L.tip(0, 180, "Flip the lever, then use what's behind it.")
    L.plan(to("switch:s1"), E, R, to("plate:p2"), wait(20), R, R, to("plate:p1"), wait(20), R, to("coll:c10"), to("exit"))
    levels.append(L)

    # ================= CHAPTER 3 : AFTER HOURS =================
    L = Lvl(11, 3, "Last Game", "ch3_night_wall", 960, "Time the light bridge.")
    L.start(40, intro="intro_11").exit(920)
    L.floor(0, 620).floor(700, 960)
    L.plate("p1", 140).door("d1", 300, 158, 80, ["p1"]).eswitch("e1", 420, G, time=1.8).bridge("b1", 620, G, 80, ["e1"])
    L.coll("c11", 760, G, "photo")
    L.fig("paolo", 840, facing=-1).trig(780, 0, 80, 238, "paolo_1")
    deco(L, [("hoop", 150), ("lamp", 360), ("hoop", 780), ("bench", 520)])
    L.tip(0, 300, "The panel's glow lasts under two seconds.").tip(300, 620, "A ghost can press it while you wait at the gap.")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("eswitch:e1"), wait(80), E, R, to("coll:c11"), to("exit"))
    levels.append(L)

    L = Lvl(12, 3, "The Closed Store", "ch1_diner", 960, "Three plates. Three Echoes.", style="metal", tone=(120, 126, 160), sky=[(8, 10, 26), (34, 30, 66)], weather="none")
    L.start(40, intro="intro_12").exit(900)
    L.floor(0, 960).ow(210, 198, 70).ow(300, 160, 60).ow(380, 122, 70)
    L.plate("p1", 140).plate("p2", 235, 198).plate("p3", 405, 122).door("d1", 620, 158, 80, ["p1", "p2", "p3"])
    L.coll("c12", 330, 160, "note")
    L.graf("g12_open", "old_skate", 700, 120, lore="g12_open", reveal="player_near", radius=60)
    L.fig("mika", 780).trig(740, 0, 80, 238, "mika_1")
    deco(L, [("vending", 60), ("lamp", 560), ("bin", 700)])
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, R, to("plate:p3"), wait(20), R, to("coll:c12"), to("exit"))
    levels.append(L)

    L = Lvl(13, 3, "Below the Tracks", "ch3_subway_dark", 1100, "Kill the current on both rails.", style="tile", tone=(130, 130, 150),
            ambient={"hum": 0.5, "train": 0.5, "drip": 0.5})
    L.start(40, intro="intro_13").exit(1040)
    L.floor(0, 1100).plat(60, 198, 50, style="metal").plat(130, 160, 50, style="metal")
    L.hazard("h1", 360, 222, 140, off_when=["p1"]).hazard("h2", 700, 222, 110, off_when=["p2"])
    L.plate("p1", 180).plate("p2", 580)
    L.coll("c13", 155, 160, "sticker")
    deco(L, [("bench", 250), ("bin", 530), ("lamp", 640), ("bench", 900)])
    L.tip(300, 560, "Two rails, two plates. Echoes stay put.")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, to("coll:c13"), to("exit"))
    levels.append(L)

    L = Lvl(14, 3, "11:47", "ch3_subway_lit", 960, "Three Echoes, one narrow window.", style="tile", ambient={"hum": 0.5, "train": 0.35, "drip": 0.5})
    L.start(40, intro="intro_14", outro="outro_14").exit(920)
    L.floor(0, 720).floor(800, 960)
    L.plate("p1", 140).door("d1", 250, 158, 80, ["p1"]).plate("p2", 340).door("d2", 450, 158, 80, ["p2"])
    L.eswitch("e1", 520, G, time=1.7).bridge("b1", 720, G, 80, ["e1"])
    L.coll("c14", 860, G, "fragment")
    L.graf("g14_1147", "msg_1147", 540, 80, lore="g14_1147")
    L.prop("clock", 600, 150).fig("paolo", 600, x1=660, speed=22).fig("mika", 880, facing=-1)
    deco(L, [("lamp", 80), ("bench", 190), ("bin", 400)])
    L.tip(0, 500, "Hold two doors open, then time the last panel.")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, R, to("eswitch:e1"), wait(75), E, R, to("coll:c14"), to("exit"))
    levels.append(L)

    L = Lvl(15, 3, "No One Remembers", "ch3_station_street", 960, "Stand in all three marks.", style="concrete", tone=(130, 130, 160), sky=[(12, 12, 36), (60, 40, 90)])
    L.start(40, intro="intro_15").exit(900)
    L.floor(0, 960).plat(360, 198, 64).plat(450, 160, 64)
    L.mural("m15", [[300, G, 24], [380, 198, 24], [470, 160, 24]], "mural_three", "mural_three_rev", 600, 120)
    L.door("d1", 700, 158, 80, ["m15"], latch=True)
    L.graf("g15_dla", "msg_dontlookaway", 120, 100, reveal="echo_near", under="layer_old", lore="g15_dla", radius=100)
    L.coll("c15", 800, G, "photo")
    L.fig("rae", 240).trig(220, 0, 60, 238, "rae_1").trig(720, 0, 40, 238, "outro_15")
    deco(L, [("lamp", 60), ("bin", 180), ("lamp", 560), ("bench", 820)])
    L.plan(R, to("zone:m15:0"), wait(20), R, R, to("zone:m15:1"), wait(20), R, to("zone:m15:2"), wait(30), to("coll:c15"), to("exit"))
    levels.append(L)

    # ================= CHAPTER 4 : THE LAST WALL =================
    L = Lvl(16, 4, "The Other Side", "ch3_night_wall", 960, "Lift, lever, bridge.", style="brick", tone=(140, 136, 178))
    L.start(40, intro="intro_16").exit(900, 150)
    L.floor(0, 300).block(300, 262, 36, 8)
    L.block(336, 118, 284, 152).block(700, 150, 260, 120)
    L.plate("p1", 140).elev("el1", 300, G, 118, ["p1"])
    L.plate("p2", 470, 118).door("d1", 560, 38, 80, ["p2"]).switch("s1", 380, 118).bridge("b1", 620, 118, 80, ["s1"])
    L.coll("c16", 780, 150, "fragment")
    L.prop("lamp", 60).prop("ac", 420, 118)
    L.tip(0, 290, "Every plate you leave an Echo on stays held.")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, to("switch:s1"), E, to("coll:c16"), to("exit"))
    levels.append(L)

    L = Lvl(17, 4, "Familiar Faces", "ch3_station_street", 960, "Two doors, three plates.", tone=(140, 134, 176))
    L.start(40, intro="intro_17").exit(900)
    L.floor(0, 960).ow(400, 198, 70)
    L.plate("p1", 130).door("d1", 260, 158, 80, ["p1"]).plate("p2", 330).plate("p3", 440, 198).door("d2", 520, 158, 80, ["p2", "p3"])
    L.coll("c17", 830, G, "item")
    L.fig("mika", 170).fig("paolo", 620).fig("rae", 700).fig("tonton", 790, facing=-1)
    L.trig(150, 0, 60, 238, "mika_2").trig(760, 0, 60, 238, "tonton_1")
    deco(L, [("lamp", 60), ("bench", 200), ("lamp", 580), ("bin", 860)])
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, R, to("plate:p3"), wait(20), R, to("coll:c17"), to("exit"))
    levels.append(L)

    L = Lvl(18, 4, "Every Previous Step", "ch2_neon_alley", 1100, "Lift, door, then the last window.", style="metal", tone=(150, 148, 188))
    L.start(40, intro="intro_18").exit(1060)
    L.floor(0, 250).block(250, 262, 36, 8).floor(286, 780).floor(860, 1100)
    L.plat(286, 150, 274, h=10)
    L.hazard("h1", 300, 222, 260)
    L.plate("p1", 110).plate("p2", 180).elev("el1", 250, G, 150, ["p1"])
    L.eswitch("e1", 620, G, time=2.0).door("d1", 700, 158, 80, ["p2"]).bridge("b1", 780, G, 80, ["e1"])
    L.coll("c18", 950, G, "note")
    deco(L, [("lamp", 70), ("lamp", 600), ("bin", 900)])
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, R, to("eswitch:e1"), wait(60), E, R, to("coll:c18"), to("exit"))
    levels.append(L)

    L = Lvl(19, 4, "The Last Wall", "ch3_night_wall", 960, "Complete the wall.", style="brick", tone=(150, 146, 190))
    L.start(40, intro="intro_19").exit(900)
    L.floor(0, 960).plat(430, 198, 64).plat(520, 160, 64)
    L.plate("p1", 120).door("g1", 260, 158, 80, ["p1"], style="gate")
    L.mural("m19", [[350, G, 24], [440, 198, 24], [530, 160, 24]], "mural_last_open", "mural_last_done", 330, 60)
    L.door("d1", 660, 158, 80, ["m19"], latch=True)
    L.coll("c19", 800, G, "photo")
    L.trig(640, 0, 40, 238, "outro_19")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("zone:m19:0"), wait(20), R, R, to("zone:m19:1"), wait(20), R, to("zone:m19:2"), wait(30), to("coll:c19"), to("exit"))
    levels.append(L)

    L = Lvl(20, 4, "Loopback", "ch4_bedroom", 960, "Let every previous step hold the door.", style="wood", tone=(160, 150, 190))
    L.start(40, intro="intro_20").exit(860, G, needs=["p1", "p2", "p3"])
    L.floor(0, 960).plat(250, 196, 70).plat(350, 154, 70)
    L.plate("p1", 130).plate("p2", 275, 196).plate("p3", 375, 154)
    L.coll("c20", 620, G, "note")
    L.graf("g20_loop", "loop_symbol", 440, 40, reveal="needs", ids=["p1", "p2", "p3"])
    L.trig(700, 0, 80, 238, "final_1")
    L.plan(R, to("plate:p1"), wait(20), R, R, to("plate:p2"), wait(20), R, R, to("plate:p3"), wait(20), R, to("coll:c20"), to("exit"))
    levels.append(L)
    return levels


def write():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.startswith("level_"): os.remove(os.path.join(OUT, f))
    for L in build_all():
        with open(os.path.join(OUT, f"level_{L.d['id']:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(L.d, f, indent=1)
    print("levels written:", len(build_all()))


if __name__ == "__main__":
    write()
