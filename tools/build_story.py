"""Story content for LOOPBACK -> data/story/story.json (dialogue, lore entries, chapter cards, ending)."""
import json, os

N, J, M, P, R, T = "NICO", "JUNO", "MIKA", "P", "RAE", "TONTON"
def L(who, text): return {"who": who, "text": text}

DIALOGUE = {
 "intro_1": [L(N, "Four years. Lowline got smaller while I was gone. Or I got bigger."),
             L(N, "Last week a postcard showed up. No stamp. A kite with a looping tail. Two words: COME BACK."),
             L(N, "Juno's mark. So. Here I am.")],
 "kite_1": [L(N, "That's her tag. The yellow is still tacky."), L(N, "Four years. It shouldn't even be here.")],
 "outro_1": [L(N, "Somebody just ran past the far end of the alley. Green beanie."), L(N, "...That was my beanie."), L(N, "Okay. Weird. Walking faster.")],
 "intro_2": [L(N, "Sealed door. A pressure plate in the floor and nothing heavy enough to hold it."),
             L(N, "My head is ticking. Like a metronome. Press R, move, press R again.")],
 "outro_2": [L(N, "I just watched myself cross the street and hold a door open. For me."), L(N, "Juno. What did you do to this place?")],
 "intro_3": [L(N, "Old habits. I used to climb here every night just to be above everything.")],
 "intro_5": [L(N, "Two plates. Two of me. I can count that high.")],
 "outro_5": [L(J, "You're early. Or late. Hard to tell in here."), L(N, "Juno?"), L(N, "...Just rain."), L(N, "She knew I'd come. She knew WHEN.")],
 "intro_6": [L(N, "Layers. Rae always said a wall remembers everything, you just have to paint over the right thing."),
             L(N, "That panel only stays lit for a few seconds. A ghost of me could get there first.")],
 "outro_7": [L(N, "THREE OF US. Juno, me... and whoever has been walking behind me."), L(N, "I've had company this whole time.")],
 "intro_8": [L(N, "The old signal lamp. Two blinks, pause, two blinks. 'I'm here.'"), L(N, "She taught me that on this roof. I forgot. She didn't.")],
 "intro_9": [L(N, "Mika's uncle's shop. Sparks all over the floor. Somebody left the power on for four years."), L(N, "And Juno's locker. Number nine.")],
 "intro_10": [L(N, "EXIT, with an arrow. In Juno's handwriting."), L(N, "Last time she drew an arrow she was wrong on purpose. Messages that arrive before the events... she's writing from somewhere later.")],
 "outro_10": [L(J, "I keep getting the order wrong. Sorry. You weren't supposed to see the first draft."), L(N, "Juno, where are you?"), L(J, "Platform 2. 11:47. Same as always.")],
 "intro_11": [L(N, "The Last Game. Twenty-one, nineteen. P hit the shot at 11:30. The scoreboard hasn't moved since.")],
 "paolo_1": [L(P, "Yo. Nico? Thought you took the last train."), L(N, "Paolo?"), L(P, "I keep missing the same shot. Twenty-one, nineteen. You'd think I'd learn."), L(N, "Where's Juno?"), L(P, "...Who?")],
 "intro_12": [L(N, "Mika's shop. Door's locked, lights are on. Three registers, three buttons.")],
 "mika_1": [L(M, "We close at midnight. Always."), L(N, "Mika, it's been four years."), L(M, "It's 11:41. It's always 11:41. Do you want a coffee?")],
 "intro_13": [L(N, "Platform 2. The rail's still live."), L(N, "Fits. Last train out, 11:47. The one I took. The one she missed.")],
 "intro_14": [L(N, "11:47. The big clock is wet. Everything down here is stuck in one minute."), L(J, "Hi. I'm out of time to explain. Keep walking.")],
 "outro_14": [L(N, "I remember the platform. I remember the fight."), L(N, "I said, 'I'm not waiting for you to paint another wall.' She said, 'Then don't wait. Just come back.'"),
              L(N, "And I got on the train. I left. And it has been 11:47 ever since.")],
 "intro_15": [L(N, "Nobody remembers me. Or her. I've asked the same neighbours the same question all night.")],
 "rae_1": [L(R, "A writer named Juno? Honey, I'd remember that."), L(R, "...Wouldn't I?")],
 "outro_15": [L(R, "There's a wall past the tunnel. I painted a kite on it once. I don't remember why."), L(N, "That's the one.")],
 "intro_16": [L(N, "The other side of the tunnel. The graffiti faces me now."), L(N, "She painted these from over here. For me.")],
 "intro_17": [L(N, "Familiar faces. Everyone I left behind, looping. They're not frozen. They're waiting.")],
 "tonton_1": [L(T, "mmf. mm-mmf."), L(N, "...Yeah. Me too, buddy.")],
 "mika_2": [L(M, "You're letting the door close, Nico."), L(N, "I know. I'm trying.")],
 "intro_18": [L(N, "Every previous step. The Echoes aren't tricks. They're every version of me that should have stayed.")],
 "intro_19": [L(N, "The Last Wall. Two figures. One of them finished. The other one is mine, and it's still blank."),
              L(N, "Three of me, and one of her. Everyone I was that night.")],
 "outro_19": [L(J, "Come on. One more door.")],
 "intro_20": [L(N, "Her room. Exactly the way she left it. The clock on the wall says 11:47."), L(J, "Took you long enough.")],
 "final_1": [L(N, "Juno."), L(J, "You're late."), L(N, "I'm back."), L(J, "...That's different.")],
}

LORE = {
 "g1_kite": ("KITE TAG", "graffiti", "A kite with a looping tail. Juno's mark. The yellow is still tacky, and it shouldn't be: she hasn't been seen in Lowline in four years."),
 "n1_bench": ("Bench Carvings", "note", "Initials under years of gum: N+J. R+P. 'MIKA WAS HERE.' Someone scratched a fresh line over them last night: STILL WAITING."),
 "c1": ("Water Tower, Summer", "photo", "Two kids on a roof. One in a green beanie, one in a yellow hoodie holding a kite string. On the back, in marker: NICO + JUNO. NEVER LEAVE. - J"),
 "c2": ("Circled Timetable", "note", "LAST TRAIN OUT OF LOWLINE: 11:47 PM. Someone circled it in yellow marker. Underneath: 'don't take it.'"),
 "g6_under": ("RAE + P", "graffiti", "Paint on paint. Under Juno's kite is an old couple tag: RAE + P. Rae taught Juno to hold a can. First rule of the wall: say something true."),
 "c3": ("Kite Sticker", "sticker", "Juno printed these at the copy shop. Lampposts. Mailboxes. Your backpack, without asking. 'If you lose me,' she said, 'follow the kites.'"),
 "c4": ("Spray Can Cap", "item", "A yellow cap chewed smooth on one side. Juno chewed these when she was thinking. Which was always."),
 "g5_notyet": ("NOT YET", "graffiti", "Fresh cyan paint, visible only when a ghost of you walks past. Whoever wrote it knew you would be standing here before you did."),
 "c5": ("Mika's Receipt", "note", "Three iced coffees and one yellow marker. 11:41 PM. On the back, in Mika's writing: 'she said she'd be five minutes.'"),
 "m1": ("THREE OF US", "graffiti", "Three shadows beside a figure in yellow. Now that they're lit, you notice all three are wearing your beanie."),
 "c7": ("Three on a Roof", "photo", "Juno, Nico, and a blur at the edge of the frame. Juno wrote underneath: 'the third one is always in the way. I'm keeping him.'"),
 "c8": ("Signal Log", "note", "Two blinks, pause, two blinks: I'M HERE. Juno's code from the water tower. She added a line: 'if you see it, I'm still alive. Probably.'"),
 "g8_iseeyou": ("I SEE YOU", "graffiti", "Painted across the water tower. The paint dried in the shape of someone who stood exactly where you are standing."),
 "c9": ("Locker Nine", "item", "Inside: half a sketch of a train, a kite, and a clock stopped at 11:47. In block letters: I KEEP GETTING IT WRONG."),
 "n9_shop": ("Mika's Shelf", "note", "A shoebox of receipts, every one stamped 11:41. Mika's uncle taped a note to the register: 'DON'T RESET THE CLOCK. SHE'S COMING BACK.'"),
 "c10": ("COMBACK", "sticker", "A sticker with a deliberate typo: one word, no space. Juno's joke: she never planned on you leaving."),
 "g10_late": ("YOU'RE LATE", "graffiti", "A message that is dated tomorrow, in Juno's hand. Underneath, someone else wrote 'we know' in marker."),
 "c11": ("Last Game, 21-19", "photo", "P at the line. Rae on the bench with a sketchbook. Juno in the corner of the frame, laughing, kite in one hand. The court clock says 11:30."),
 "c12": ("Mika's Ledger", "note", "'Juno bought a full set of paint. Said it was the last wall she'd ever need. Left her kite here to hold her spot.'"),
 "g12_open": ("OPEN 24H", "graffiti", "A neon OPEN sign hand-painted over the shutter. It has been lit for four years straight."),
 "c13": ("Platform 2", "sticker", "Stuck to the rail: PLATFORM 2 - 11:47. The ride out of Lowline that night wasn't a bus. It was the last train."),
 "c14": ("Memory Fragment: Clock", "fragment", "The clock face is wet. 11:47. The hands don't move. Behind you, footsteps repeat. Yours."),
 "g14_1147": ("11:47", "graffiti", "Big red numbers, over and over, layered like tree rings. Someone has been repainting this minute for a very long time."),
 "c15": ("Missing Poster", "photo", "MISSING - JUNO R. Last seen painting near Platform 2. 'If found, tell her she's late.' It's in your handwriting. You don't remember writing it."),
 "g15_dla": ("DON'T LOOK AWAY", "graffiti", "A warning from the future. Under it, older paint: RAE + P. Lowline keeps what it forgets underneath."),
 "c16": ("The Other Side", "fragment", "The tunnel's other side mirrors the first. Except here the graffiti faces you. Juno painted it from this side, for you."),
 "c17": ("Four Keepsakes", "item", "Paolo's lighter. Mika's keys. Rae's brush. Tonton's pacifier. Lined up on a ledge in order. Everyone is here but you."),
 "c18": ("Juno's Loop Rules", "note", "1. It always starts at 11:47. 2. If you walk it alone, you'll miss it. 3. Bring everyone you were that night. Every previous step holds the door."),
 "c19": ("Sketch: The Last Wall", "photo", "Two figures, a kite string looped between them. Caption: 'when he comes back, finish this.'"),
 "c20": ("A Note on the Desk", "note", "I never left. I just kept the door open. - J.   P.S. The loop isn't a trap, Nico. It's a held door."),
}

CHAPTERS = {
 "1": {"title": "FAMILIAR STREETS", "lines": ["Lowline, 10:58 PM. Rain.", "Nothing has changed, except everything."]},
 "2": {"title": "PAINTED MEMORIES", "lines": ["Follow the kites.", "They know where you're going before you do."]},
 "3": {"title": "AFTER HOURS", "lines": ["11:47 PM.", "Same minute. Same night."]},
 "4": {"title": "THE LAST WALL", "lines": ["Every previous step."]},
}

ENDING = [
 {"bg": "ch4_bedroom", "lines": ["11:47 PM.", "The train does not leave."]},
 {"bg": "ch4_bedroom", "lines": ["JUNO: You came back.", "NICO: I'm sorry I left.", "JUNO: You didn't leave. You just got on the wrong side of the door."]},
 {"bg": "ch4_bedroom", "lines": ["Three shadows, one wall, two figures.", "The kite string loops back on itself."]},
 {"bg": "ch4_bedroom", "lines": ["11:48 PM.", "Somewhere in Lowline a clock finally moves."]},
 {"bg": "ch4_bedroom", "lines": ["Morning smells like paint.", "Two tags on the same wall: a kite, and a green beanie.", "Maybe it was a memory. Maybe it was her.", "In Lowline, it's the same thing."]},
]

CREDITS = [
 ("LOOPBACK", ""), ("Design, code, art processing, level design", "Claude (Anthropic) with the player's character art"),
 ("Protagonist and neighbour character art", "Supplied by the player (processed into sprites)"),
 ("Environment paintings", "Supplied by the player (reprocessed to pixel backdrops)"),
 ("Music and sound", "Procedurally synthesised in Python (numpy)"),
 ("Fonts", "Anton, Comic Relief, Archivo Black (OFL); DejaVu Sans Bold"),
 ("Made with", "Python, Pygame, Pillow, NumPy"), ("Thank you for walking it with every previous step.", ""),
]


def build():
    out = {
        "dialogue": DIALOGUE,
        "lore": {k: {"title": v[0], "kind": v[1], "text": v[2]} for k, v in LORE.items()},
        "chapters": CHAPTERS, "ending": ENDING, "credits": CREDITS,
    }
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "story", "story.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    return out


if __name__ == "__main__":
    build(); print("story written")
