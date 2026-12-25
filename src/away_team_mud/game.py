"""Away Team MUD: an original, generic science-fiction text adventure.

No franchise characters, ships, terminology, text, or assets are used.
All names, places, and prose in this module were written for this project.
"""

from __future__ import annotations

import json
import os
import random
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

__version__ = "0.2.0"

DIRECTIONS = {
    "n": "north", "north": "north",
    "s": "south", "south": "south",
    "e": "east", "east": "east",
    "w": "west", "west": "west",
    "u": "up", "up": "up",
    "d": "down", "down": "down",
}

SHIP_ROOMS = {"bridge", "lab", "sickbay", "corridor", "mess", "engineering", "transporter"}
PLANET_ROOMS = {"surface", "ridge", "relay", "riverbed", "cave", "ruins", "vault"}

ARTICLES = {"a", "an", "the"}
NPC_ALIASES = {
    "lab": {"lieutenant", "lt", "reyes"},
    "sickbay": {"dr", "doctor", "doc", "okafor"},
    "engineering": {"chief", "engineer", "lindqvist"},
    "transporter": {"ensign", "park"},
}
BAD_SLOT = "Slot names use letters, numbers, '-' or '_' only."

HELP = """Commands:
  look (l)              Describe where you are
  look at <thing>       Same as examine
  go <direction>        Move: n, s, e, w, u, d (or north/south/east/west/up/down)
  n / s / e / w / u / d Move directly
  examine <thing> (x)   Inspect an item, crew member, creature, or room
  take <item>           Pick up an item you can see
  drop <item>           Set down an item you are carrying
  use <item>            Use a tool, medkit, ration, sample case, or power cell
  talk [person]         Speak with a crew member in the room
  scan                  Scan the area with your hand scanner
  hail                  Open a comm channel and hail whoever may answer
  away                  Beam to the planet surface (from the transporter room);
                        use it again planetside (not in the vault) to beam back
  attack                Discourage a hostile creature here, if any
  calm                  Try a peaceful approach with local wildlife (needs ration)
  inventory (i)         List what you are carrying
  crew                  List the away team
  map (m)               Show ASCII map of the starship deck or planet surface
  log (journal)         View mission objectives and current Captain's score
  status                Health, location, score, and mission progress
  save [slot]           Save progress locally (default slot: quicksave)
  load [slot]           Load a saved session
  help (?)              This help
  quit (q)              End the session"""


ITEM_DESCRIPTIONS: dict[str, str] = {
    "hand scanner": (
        "A pocket-sized multi-band sensor with a scuffed brass bezel and a "
        "cheerful amber readout."
    ),
    "communicator": (
        "A folding short-range transceiver tuned to the ship's primary band."
    ),
    "medkit": (
        "A compact field trauma kit stocked by Dr. Okafor. 'use medkit' "
        "restores up to 40 health."
    ),
    "spanner": (
        "Chief Lindqvist's favourite torque spanner, slightly warm from the "
        "engine bay. Ideal for stubborn bolts and old relay dishes."
    ),
    "ration pack": (
        "Sealed dried fruit, oat biscuits, and salted roots. Surprisingly "
        "popular with both away teams and curious planetary wildlife."
    ),
    "thermos of tea": (
        "Still piping hot! Smells of bergamot and good intentions. "
        "'use tea' restores 15 health."
    ),
    "sample case": (
        "A cushioned aluminium field box with sterile vials. Use it at a "
        "mineral vein to collect geological samples."
    ),
    "mineral sample": (
        "A sealed vial of shimmering rust-gold crystals from the dry riverbed. "
        "Lt. Reyes in the Science Lab would love to examine it."
    ),
    "power cell": (
        "A palm-sized crystalline battery pulsing with cool blue light, "
        "found in the tidal cave."
    ),
    "beacon core": (
        "A palm-sized sphere of pale alloy, humming softly with a patient, "
        "repeating greeting signal. Bring it back via the transporter."
    ),
    "ancient star chart": (
        "A thin glass wafer etched with constellations no human telescope has "
        "catalogued yet. Lt. Reyes can decode it in the Science Lab."
    ),
}


@dataclass
class Room:
    key: str
    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    items: list[str] = field(default_factory=list)
    scan: str = ""
    npc: str = ""


def build_world() -> dict[str, Room]:
    rooms = [
        Room(
            "bridge", "Bridge",
            "A quiet command deck. A wide viewscreen shows a rust-red planet "
            "turning slowly below. Consoles murmur; the captain's chair is empty "
            "because the captain is, for once, you.",
            {"south": "corridor", "east": "sickbay", "west": "lab"},
            scan="Long-range scan: one temperate planet, breathable air, "
                 "faint artificial signals near the landing site and a "
                 "damaged relay dish on a northern canyon rim.",
        ),
        Room(
            "lab", "Science Lab",
            "Racks of mineral trays, star-charts pinned to corkboards, and a "
            "low humming spectrometer. Lieutenant Reyes looks up from a "
            "waveform display with an eager grin.",
            {"east": "bridge"},
            items=["ration pack"],
            scan="Lab scan: the planetary signal repeats every 4.2 seconds. "
                 "Reyes thinks it is an automated greeting beacon.",
            npc="Lieutenant Reyes",
        ),
        Room(
            "corridor", "Corridor",
            "A curved corridor lit by soft strips of light. Doors hiss "
            "politely as crew members pass with purposeful strides.",
            {"north": "bridge", "south": "engineering", "east": "transporter", "west": "mess"},
            scan="Shipboard scan: all decks nominal. Someone has left a "
                 "half-finished cup of tea on a wall ledge. Again.",
        ),
        Room(
            "mess", "Crew Mess",
            "Warm overhead lamps, bolted wooden tables, and a viewport showing "
            "slow-turning stars. A kettle hums quietly beside a tin of biscuits.",
            {"east": "corridor"},
            items=["thermos of tea"],
            scan="Mess scan: tea temperature optimal, biscuit reserves at 62%.",
        ),
        Room(
            "sickbay", "Sickbay",
            "Beds, blinking monitors, and the reassuring smell of antiseptic. "
            "Dr. Okafor raises an eyebrow at you over a data slate.",
            {"west": "bridge"},
            items=["medkit"],
            scan="Medical scan: you are in acceptable shape. The doctor "
                 "suggests it stay that way.",
            npc="Dr. Okafor",
        ),
        Room(
            "engineering", "Engineering",
            "The engine core hums behind shielding, a steady heartbeat of "
            "light. Chief Lindqvist wipes her hands and nods at you.",
            {"north": "corridor"},
            items=["spanner"],
            scan="Engineering scan: core stable, power reserves at 94%. "
                 "The chief says do not touch anything glowing.",
            npc="Chief Lindqvist",
        ),
        Room(
            "transporter", "Transporter Room",
            "A raised platform with six glowing pads. Ensign Park stands "
            "ready at the console, one hand hovering over the sliders.",
            {"west": "corridor"},
            scan="Transporter scan: landing site locked. Weather fair, "
                 "wind light, no storms within fifty kilometres.",
            npc="Ensign Park",
        ),
        Room(
            "surface", "Planet Surface",
            "Red dust, low scrub, and a sky the colour of weak tea. A ring "
            "of weathered standing stones marks the landing site. Something "
            "rustles in the scrub to the east, and a dry riverbed winds south.",
            {"east": "ruins", "north": "ridge", "south": "riverbed"},
            items=["sample case"],
            scan="Surface scan: breathable air, trace minerals in the dry "
                 "riverbed to the south, and a large warm-blooded life sign "
                 "to the east.",
        ),
        Room(
            "ridge", "Rocky Ridge",
            "From the ridge you can see a dry riverbed winding toward "
            "distant mesas. The wind carries a faint, regular chiming from "
            "the east, and a tilted metal dish glints on the canyon rim north.",
            {"south": "surface", "east": "ruins", "north": "relay"},
            scan="Ridge scan: the chiming comes from the ruins. To the north, "
                 "an old directional relay dish is jammed off-axis.",
        ),
        Room(
            "relay", "Canyon Relay Dish",
            "A weathered lattice tower overlooking a red gorge. Its parabolic "
            "dish is wedged sideways by a sheared housing bolt; a couple of "
            "sturdy turns with a proper spanner could realign it.",
            {"south": "ridge"},
            scan="Relay scan: power bus intact, mechanical azimuth lock "
                 "jammed. Repairing it would amplify the beacon archive.",
        ),
        Room(
            "riverbed", "Dry Riverbed",
            "Smooth rust-coloured cobbles mark an ancient watercourse. "
            "Veins of shimmering golden crystal glint in the exposed clay "
            "bank, and a cool shadowed cave mouth opens to the east.",
            {"north": "surface", "east": "cave"},
            scan="Riverbed scan: rare silicate crystals embedded in the clay. "
                 "A field sample case could collect them cleanly.",
        ),
        Room(
            "cave", "Tidal Cave",
            "Cool air and the gentle drip of mineral water. Pale turquoise "
            "moss glows faintly along the vaulted ceiling, illuminating a "
            "smooth alcove left by whoever built the outpost above.",
            {"west": "riverbed"},
            items=["power cell"],
            scan="Cave scan: harmless bioluminescent moss and a surprisingly "
                 "intact ancient power cell resting in the alcove.",
        ),
        Room(
            "ruins", "Ruined Outpost",
            "Broken walls of pale stone. A dented beacon half-buried in "
            "dust still chimes, patient as a clock. Half-hidden steps lead "
            "down into a dark chamber beneath the floor.",
            {"west": "surface", "north": "ridge", "down": "vault"},
            items=["beacon core"],
            scan="Ruins scan: the beacon is old, harmless, and still "
                 "transmitting a simple repeating greeting. Below the stone "
                 "steps lies an unpowered subterranean vault.",
        ),
        Room(
            "vault", "Sunken Vault",
            "A circular stone chamber lined with carved star-maps. At its "
            "centre stands a dark crystal pedestal with a palm-sized power "
            "socket, waiting patiently for a charge.",
            {"up": "ruins"},
            items=["ancient star chart"],
            scan="Vault scan: an archive projector lies dormant in the "
                 "pedestal. A compatible power cell would awaken it.",
        ),
    ]
    return {room.key: room for room in rooms}


CREW = [
    ("Captain Vale", "commanding officer (you, on a good day)"),
    ("Dr. Okafor", "chief medical officer, eyebrow specialist (Sickbay)"),
    ("Chief Lindqvist", "chief engineer, guardian of the glowing things (Engineering)"),
    ("Ensign Park", "transporter operator, steady hands (Transporter Room)"),
    ("Lieutenant Reyes", "science officer, scanner enthusiast (Science Lab)"),
]


def default_save_dir() -> Path:
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg and Path(xdg).is_absolute() else Path.home() / ".local" / "share"
    return base / "away-team-mud" / "saves"


def find_item(query: str, names: list[str]) -> str | None:
    """Match a typed name against whole words (or 3+ letter word prefixes)."""
    words = [w for w in query.split() if w not in ARTICLES]
    if not words:
        return None
    wanted = " ".join(words)
    if wanted in names:
        return wanted
    for name in names:
        parts = name.split()
        if all(w in parts or (len(w) >= 3 and any(p.startswith(w) for p in parts))
               for w in words):
            return name
    return None


class Game:
    """A deterministic, testable game session."""

    def __init__(self, seed: int = 42, colour: bool = False) -> None:
        self.rng = random.Random(seed)
        self.seed = seed
        self.colour = colour
        self.rooms = build_world()
        self.location = "bridge"
        self.visited: set[str] = {"bridge"}
        self.health = 100
        self.inventory: list[str] = ["hand scanner", "communicator"]
        self.creature_health = 30
        self.creature_alive = True
        self.creature_pacified = False
        self.hailed = False
        self.scanned_surface = False
        self.relay_repaired = False
        self.sample_collected = False
        self.sample_analyzed = False
        self.vault_powered = False
        self.beacon_recovered = False
        self.turns = 0
        self.over = False
        self.won = False

    # -- presentation -----------------------------------------------------
    def _paint(self, text: str, code: str) -> str:
        if not self.colour:
            return text
        return f"\033[{code}m{text}\033[0m"

    def banner(self) -> str:
        title = self._paint("AWAY TEAM MUD", "1;36")
        art = self._paint(
            "        ___\n"
            "   ____/   \\____\n"
            "  <  o o o o o  >\n"
            "   \\___________/",
            "36",
        )
        return (
            f"{art}\n"
            f"{title}  (seed {self.seed})\n"
            "An original text adventure of starships and strange planets.\n"
            "Type 'help' for commands, 'map' for deck/surface plan, 'log' for objectives.\n\n"
            + self.look()
        )

    def look(self) -> str:
        room = self.rooms[self.location]
        lines = [self._paint(room.name, "1;33"), room.description]
        if self.location == "relay" and self.relay_repaired:
            lines.append(
                self._paint("The relay dish now tracks smoothly skyward, humming softly.", "32")
            )
        if self.location == "vault" and self.vault_powered:
            lines.append(
                self._paint(
                    "Golden starlight fills the chamber as the holographic archive "
                    "projects a rotating map of peaceful trade routes.",
                    "36",
                )
            )
        if room.items:
            lines.append(
                "You can see: "
                + self._paint(", ".join(room.items), "1;32")
                + "."
            )
        if self.location == "ruins":
            if self.creature_pacified:
                lines.append(
                    self._paint(
                        "The shaggy, six-legged creature lounges happily in the "
                        "sun, nibbling dried fruit and purring like a kettle.",
                        "32",
                    )
                )
            elif self.creature_alive:
                lines.append(
                    self._paint(
                        "A shaggy, six-legged creature watches you from the "
                        "scrub, unimpressed. (Try 'attack' or offer a ration with 'calm'.)",
                        "31",
                    )
                )
        exits = ", ".join(sorted(room.exits)) or "none"
        lines.append(f"Exits: {self._paint(exits, '1;37')}.")
        return "\n".join(lines)

    def score(self) -> int:
        pts = 0
        if self.beacon_recovered:
            pts += 100
        if self.won:
            pts += 50
        if self.scanned_surface:
            pts += 15
        if self.hailed:
            pts += 10
        if self.relay_repaired:
            pts += 35
        if self.sample_collected:
            pts += 25
        if self.sample_analyzed:
            pts += 25
        if self.vault_powered:
            pts += 40
        if self.creature_pacified:
            pts += 30
        elif not self.creature_alive:
            pts += 15
        if "ancient star chart" in self.inventory:
            pts += 20
        return pts

    # -- commands ---------------------------------------------------------
    def handle(self, raw: str) -> str:
        command = " ".join(raw.strip().lower().split())
        if self.over:
            return "The session has ended. Start a new one to play again."
        if not command:
            return "Say something, Captain. ('help' lists commands.)"
        self.turns += 1
        verb, _, rest = command.partition(" ")

        if verb in ("quit", "q", "exit"):
            self.over = True
            return "You sign off. The ship sails on without you, briefly."
        if verb in ("help", "?", "commands"):
            return HELP
        if verb in ("look", "l"):
            if rest.startswith("at "):
                return self._examine(rest.removeprefix("at ").strip())
            return self.look()
        if verb in DIRECTIONS:
            return self._move(DIRECTIONS[verb])
        if verb in ("go", "move", "walk"):
            if rest in DIRECTIONS:
                return self._move(DIRECTIONS[rest])
            return "Go where? Try: go n, go south, go east, go west, go up, go down."
        if verb in ("examine", "x", "inspect"):
            return self._examine(rest)
        if verb == "scan":
            return self._scan()
        if verb == "hail":
            return self._hail()
        if verb == "away":
            return self._away()
        if verb in ("attack", "fight", "hit"):
            return self._attack()
        if verb in ("calm", "befriend", "offer", "feed"):
            return self._calm()
        if verb in ("take", "get", "pick"):
            return self._take(rest.removeprefix("up ").strip())
        if verb in ("drop", "leave", "put"):
            return self._drop(rest.removeprefix("down ").strip())
        if verb == "use":
            return self._use(rest.strip())
        if verb in ("talk", "speak", "ask"):
            return self._talk(rest.removeprefix("to ").strip())
        if verb in ("inventory", "i", "inv"):
            if not self.inventory:
                return "You are carrying nothing but optimism."
            return "Carrying: " + ", ".join(self.inventory) + "."
        if verb == "crew":
            return "Away team roster:\n" + "\n".join(
                f"  {name} — {role}" for name, role in CREW)
        if verb in ("map", "m"):
            return self._render_map()
        if verb in ("log", "journal", "objectives", "mission"):
            return self._mission_log()
        if verb == "status":
            return self._status()
        if verb == "save":
            return self._save(rest.strip() or "quicksave")
        if verb == "load":
            return self._load(rest.strip() or "quicksave")
        return (f"Unknown command: '{verb}'. "
                "Type 'help' for the list of commands.")

    def _move(self, direction: str) -> str:
        room = self.rooms[self.location]
        target = room.exits.get(direction)
        if target is None:
            return f"You cannot go {direction} from here."
        self.location = target
        self.visited.add(target)
        return self.look()

    def _is_npc(self, name: str) -> bool:
        words = [w for w in name.replace(".", "").split() if w not in ARTICLES]
        aliases = NPC_ALIASES.get(self.location, set())
        return bool(words) and all(w in aliases for w in words)

    def _examine(self, target: str) -> str:
        words = [w for w in target.split() if w not in ARTICLES]
        target = " ".join(words)
        if not target or target in ("room", "around", "here"):
            return self.look()
        room = self.rooms[self.location]
        if target in ("creature", "wildlife", "beast", "animal") and self.location == "ruins":
            if self.creature_pacified:
                return "The six-legged creature blinks contentedly at you, completely friendly now."
            if self.creature_alive:
                return (
                    f"A shaggy six-legged herbivore-turned-guardian (patience: "
                    f"{self.creature_health}/30). It looks hungry as much as territorial."
                )
            return "Only footprints leading back into the red scrub remain."
        item = find_item(target, self.inventory + room.items)
        if item:
            return f"{item.title()}: {ITEM_DESCRIPTIONS.get(item, 'Standard expedition gear.')}"
        if room.npc and self._is_npc(target):
            return f"{room.npc} is on duty here. Try 'talk {room.npc.split()[-1].lower()}'."
        if target in ("dish", "relay") and self.location == "relay":
            return (
                "The relay dish is aligned and transmitting cleanly."
                if self.relay_repaired
                else "A jammed bolt holds the dish off-axis. A spanner would fix it."
            )
        if target in ("pedestal", "archive", "vault") and self.location == "vault":
            return (
                "The holographic archive bathes the vault in ancient star-charts."
                if self.vault_powered
                else "A dormant crystal pedestal with an empty power-cell socket."
            )
        return f"You see nothing special about '{target}'."

    def _scan(self) -> str:
        room = self.rooms[self.location]
        if self.location in PLANET_ROOMS:
            self.scanned_surface = True
        return room.scan or "Scan complete: nothing unusual."

    def _hail(self) -> str:
        self.hailed = True
        if self.location in PLANET_ROOMS:
            boost = " Signal crystal clear thanks to that repaired relay!" if self.relay_repaired else ""
            return (
                "You hail the ship. Ensign Park answers at once: "
                f"\"Channel open, Captain. We have your signal.{boost}\""
            )
        if self.location == "bridge":
            return (
                "You hail the planet. After a pause, the old beacon "
                "answers with its patient, repeating greeting."
            )
        return (
            "You open a channel. The bridge replies: "
            "\"Go ahead, Captain.\""
        )

    def _away(self) -> str:
        if self.location == "transporter":
            self.location = "surface"
            self.visited.add("surface")
            return (
                "The world dissolves into light and reassembles as red "
                "dust and weak-tea sky.\n\n" + self.look()
            )
        if self.location in PLANET_ROOMS:
            if self.location == "vault":
                return (
                    "Too much solid rock overhead for a clean transporter lock. "
                    "Climb 'up' to the Ruined Outpost first."
                )
            self.location = "transporter"
            self.visited.add("transporter")
            note = ""
            if self.beacon_recovered:
                self.won = True
                self.over = True
                peaceful = (
                    " Even the local wildlife came out smiling."
                    if self.creature_pacified else ""
                )
                rating = self._captain_rating()
                note = (
                    f"\n\nMission complete: the beacon core is aboard, "
                    f"the crew is safe, and the doctor only raises one "
                    f"eyebrow.{peaceful} Well done, Captain.\n"
                    f"Final Score: {self.score()} points — Rating: {rating}"
                )
            return (
                "You signal the ship, and it folds back around "
                "you.\n\n" + self.look() + note
            )
        return (
            "You need the transporter room for that. "
            "It is east of the corridor."
        )

    def _captain_rating(self) -> str:
        pts = self.score()
        if pts >= 290:
            return "Legendary Explorer"
        if pts >= 230:
            return "Decorated Captain"
        if pts >= 180:
            return "Steady Commander"
        return "Mission Accomplished"

    def _attack(self) -> str:
        if self.location != "ruins" or not self.creature_alive or self.creature_pacified:
            return "There is nothing here that needs attacking."
        damage = self.rng.randint(8, 16)
        self.creature_health -= damage
        if self.creature_health <= 0:
            self.creature_alive = False
            return (
                f"You wave your arms and shout. The creature, deeply "
                f"offended, lumbers away into the scrub. "
                f"(It took {damage} points of discouragement.)"
            )
        bite = self.rng.randint(3, 9)
        self.health -= bite
        text = (
            f"You discourage the creature for {damage} points. "
            f"It nips you for {bite}. Health: {self.health}."
        )
        if self.health <= 0:
            self.health = 0
            self.over = True
            text += (
                "\nEverything goes dark. Dr. Okafor will have words "
                "about this. (Session over.)"
            )
        return text

    def _calm(self) -> str:
        if self.location == "ruins" and self.creature_pacified:
            return "The creature is already happily munching beside the ruins."
        if self.location != "ruins" or not self.creature_alive:
            return "There is no wild creature here to calm."
        if "ration pack" not in self.inventory:
            return (
                "You hold out an empty hand and speak softly. The creature "
                "sniffs hopefully — perhaps a 'ration pack' from the Science "
                "Lab would win its trust."
            )
        self.inventory.remove("ration pack")
        self.creature_pacified = True
        self.creature_alive = False
        return (
            "You gently toss a biscuit from the ration pack. The six-legged "
            "creature sniffs it, crunches happily, and curls up beside the "
            "warm stone wall like an oversized cat. Peaceful diplomacy wins!"
        )

    def _take(self, item: str) -> str:
        room = self.rooms[self.location]
        if not item:
            return "Take what? Name an item you can see."
        match = find_item(item, room.items)
        if match is None:
            return f"There is no '{item}' here."
        room.items.remove(match)
        self.inventory.append(match)
        if match == "beacon core":
            self.beacon_recovered = True
            return (
                "You lift the beacon core. It chimes once, softly, "
                "like it approves. Beam back with 'away' to finish "
                "the mission (or explore the vault 'down' first)."
            )
        return f"You take the {match}."

    def _drop(self, item: str) -> str:
        if not item:
            return "Drop what? Name an item you are carrying."
        match = find_item(item, self.inventory)
        if match is None:
            return f"You are not carrying '{item}'."
        if match in ("hand scanner", "communicator"):
            return f"Better keep your {match} — regulations and common sense both agree."
        self.inventory.remove(match)
        self.rooms[self.location].items.append(match)
        if match == "beacon core":
            self.beacon_recovered = False
        return f"You set down the {match}."

    def _use(self, item: str) -> str:
        if not item:
            return "Use what? Name an item in your inventory."
        match = find_item(item, self.inventory)
        if match is None:
            return f"You are not carrying '{item}'."
        if match == "medkit":
            if self.health >= 100:
                return "You are already at full health. Save the medkit for later."
            self.inventory.remove("medkit")
            healed = min(40, 100 - self.health)
            self.health += healed
            return f"You patch yourself up with the medkit (+{healed} health; now {self.health}/100)."
        if match == "thermos of tea":
            self.inventory.remove("thermos of tea")
            healed = min(15, 100 - self.health)
            self.health += healed
            return f"You pour a steaming cup of bergamot tea. Spirits soar (+{healed} health; now {self.health}/100)."
        if match == "ration pack":
            if self.location == "ruins" and self.creature_alive and not self.creature_pacified:
                return self._calm()
            return "Not hungry right now — though local wildlife might appreciate it."
        if match == "spanner":
            if self.location == "relay":
                if self.relay_repaired:
                    return "The Canyon Relay Dish is already aligned and humming."
                self.relay_repaired = True
                return (
                    "With two satisfying clanks of Chief Lindqvist's spanner, "
                    "the jammed bolt gives way. The relay dish swings smoothly "
                    "into alignment and locks onto orbit!"
                )
            return "You twirl the spanner thoughtfully. Nothing here needs tightening."
        if match == "sample case":
            if self.location == "riverbed":
                if self.sample_collected:
                    return "You already collected a pristine mineral sample here."
                self.sample_collected = True
                self.inventory.append("mineral sample")
                return (
                    "You chip loose a shimmering rust-gold crystal and seal it "
                    "into the sample case (acquired: mineral sample)."
                )
            return "No notable mineral veins right here. Try the Dry Riverbed."
        if match == "power cell":
            if self.location == "vault":
                if self.vault_powered:
                    return "The vault pedestal is already powered."
                self.inventory.remove("power cell")
                self.vault_powered = True
                return (
                    "You slot the glowing power cell into the crystal pedestal. "
                    "A gentle chime fills the vault as holographic constellations "
                    "bloom overhead — a peaceful welcome archive from long ago!"
                )
            return "The power cell hums softly, waiting for a matching ancient socket."
        if match == "hand scanner":
            return self._scan()
        if match == "communicator":
            return self._hail()
        return f"You fiddle with the {match}, but nothing obvious happens here."

    def _talk(self, person: str) -> str:
        room = self.rooms[self.location]
        if not room.npc:
            return "There is nobody here to chat with (try 'hail' to reach the ship)."
        if person and not self._is_npc(person):
            return f"Only {room.npc} is here right now."
        if self.location == "sickbay":
            if self.health < 100:
                healed = 100 - self.health
                self.health = 100
                return (
                    f"Dr. Okafor sighs dramatically, waves a dermal mender, and "
                    f"restores +{healed} health (now 100/100). \"Try not to "
                    f"debate six-legged wildlife next time, Captain.\""
                )
            return (
                "Dr. Okafor checks your vitals. \"Tip-top shape, Captain. "
                "Take the medkit if you're heading planetside.\""
            )
        if self.location == "engineering":
            if self.relay_repaired:
                return (
                    "Chief Lindqvist beams. \"Saw that planetary relay snap online! "
                    "Knew my spanner still had magic in it.\""
                )
            return (
                "Chief Lindqvist taps a gauge. \"Take my spanner if you spot "
                "anything jammed down on the planet — just bring it back in one piece.\""
            )
        if self.location == "transporter":
            return (
                "Ensign Park adjusts the sliders. \"Landing pad is locked, "
                "Captain. Say 'away' whenever you're ready to beam down.\""
            )
        if self.location == "lab":
            if "mineral sample" in self.inventory and not self.sample_analyzed:
                self.sample_analyzed = True
                return (
                    "Lieutenant Reyes slides your mineral sample under the "
                    "spectrometer. \"Extraordinary! Piezoelectric quartz — "
                    "that's how their ancient beacons stayed powered for centuries!\""
                )
            if "ancient star chart" in self.inventory:
                return (
                    "Lieutenant Reyes gasps at the ancient star chart. "
                    "\"Captain, these are coordinates for a whole network of "
                    "peaceful listening posts! Wait until the admiralty sees this!\""
                )
            if "ration pack" not in room.items:
                return "Lieutenant Reyes grins. \"Bring me anything interesting you find down there!\""
            return (
                "Lieutenant Reyes waves at the ration pack on the bench. "
                "\"Grab a ration pack if you're beaming down — my scans show "
                "the local fauna is friendly if offered snacks!\""
            )
        return f"{room.npc} nods politely and returns to duty."

    def _render_map(self) -> str:
        def tag(key: str, label: str) -> str:
            if key == self.location:
                text = f"[*{label}*]"
            elif key in self.visited:
                text = f"[{label}]"
            else:
                text = "[  ?  ]"
            return text.center(12)

        stem = " " * 7 + "|"
        if self.location in SHIP_ROOMS:
            lines = [
                "Starship Deck Plan  (* = you)",
                f"  {tag('lab', 'Lab')} -- {tag('bridge', 'Bridge')} -- {tag('sickbay', 'Sickbay')}",
                " " * 24 + "|",
                f"  {tag('mess', 'Mess')} -- {tag('corridor', 'Corridor')} -- {tag('transporter', 'Transp')}",
                " " * 24 + "|",
                f"  {' ' * 16}{tag('engineering', 'Engine')}",
            ]
        else:
            lines = [
                "Planet Surface & Ruins  (* = you)",
                f"  {tag('relay', 'Relay')}",
                stem,
                f"  {tag('ridge', 'Ridge')}{'-' * 9}+",
                stem + " " * 15 + "|",
                f"  {tag('surface', 'Surface')} -- {tag('ruins', 'Ruins')}  (down -> {tag('vault', 'Vault').strip()})",
                stem,
                f"  {tag('riverbed', 'River')} -- {tag('cave', 'Cave')}",
            ]
        return "\n".join(line.rstrip() for line in lines)

    def _mission_log(self) -> str:
        def box(done: bool) -> str:
            return "[x]" if done else "[ ]"

        lines = [
            f"Captain's Mission Log   (Score: {self.score()} pts)",
            "----------------------------------------------",
            "Primary Objectives:",
            f"  {box(self.beacon_recovered)} Recover the beacon core at the Ruined Outpost",
            f"  {box(self.won)} Beam back to the ship with the beacon core ('away')",
            "Optional Exploration & Science:",
            f"  {box(self.scanned_surface)} Scan the planet surface",
            f"  {box(self.relay_repaired)} Repair the Canyon Relay Dish (spanner)",
            f"  {box(self.sample_collected)} Collect mineral sample at Dry Riverbed (sample case)",
            f"  {box(self.sample_analyzed)} Have Lt. Reyes analyze the mineral sample in Science Lab",
            f"  {box(self.vault_powered)} Power the Sunken Vault archive (power cell)",
            f"  {box(self.creature_pacified)} Resolve the wildlife encounter peacefully (ration pack)",
        ]
        return "\n".join(lines)

    def _status(self) -> str:
        room = self.rooms[self.location]
        mission = (
            "beacon core recovered — beam back to finish"
            if self.beacon_recovered else
            "investigate the signal on the planet surface")
        return (
            f"Health: {self.health}/100\n"
            f"Location: {room.name}\n"
            f"Score: {self.score()} pts\n"
            f"Turns taken: {self.turns}\n"
            f"Mission: {mission}"
        )

    def to_dict(self) -> dict:
        return {
            "seed": self.seed,
            "rng_state": list(self.rng.getstate()[1]),
            "location": self.location,
            "visited": sorted(self.visited),
            "health": self.health,
            "inventory": list(self.inventory),
            "room_items": {k: list(r.items) for k, r in self.rooms.items()},
            "creature_health": self.creature_health,
            "creature_alive": self.creature_alive,
            "creature_pacified": self.creature_pacified,
            "hailed": self.hailed,
            "scanned_surface": self.scanned_surface,
            "relay_repaired": self.relay_repaired,
            "sample_collected": self.sample_collected,
            "sample_analyzed": self.sample_analyzed,
            "vault_powered": self.vault_powered,
            "beacon_recovered": self.beacon_recovered,
            "turns": self.turns,
            "over": self.over,
            "won": self.won,
        }

    def load_dict(self, data: dict) -> None:
        """Restore a saved session; raises ValueError and changes nothing if invalid."""
        if not isinstance(data, dict):
            raise ValueError("save is not an object")

        fresh = Game(seed=self.seed)

        def value(key: str, kind: type):
            found = data.get(key, getattr(fresh, key))
            if type(found) is not kind:
                raise ValueError(f"bad {key}")
            return found

        def items(found: object) -> list[str]:
            if not isinstance(found, list) or not all(
                    isinstance(i, str) and i in ITEM_DESCRIPTIONS for i in found):
                raise ValueError("bad item list")
            return list(found)

        seed = value("seed", int)
        rng = random.Random(seed)
        if "rng_state" in data:
            state = data["rng_state"]
            if not isinstance(state, list) or not all(
                    type(n) is int and 0 <= n < 2**32 for n in state) or (
                    # MT19937 only ever emits zeros from this state.
                    state[:1] < [2**31] and not any(state[1:624])):
                raise ValueError("bad rng_state")
            rng.setstate((rng.VERSION, tuple(state), None))

        location = data.get("location", "bridge")
        if not isinstance(location, str) or location not in self.rooms:
            location = "bridge"
        visited = data.get("visited", [location])
        if not isinstance(visited, list) or not all(isinstance(v, str) for v in visited):
            raise ValueError("bad visited")
        room_items = data.get("room_items", {})
        if not isinstance(room_items, dict):
            raise ValueError("bad room_items")
        inventory = items(data.get("inventory", fresh.inventory))
        fresh.beacon_recovered = "beacon core" in inventory
        restored = {k: items(v) for k, v in room_items.items() if k in self.rooms}
        numbers = {k: value(k, int) for k in ("health", "creature_health", "turns")}
        flags = {k: value(k, bool) for k in (
            "creature_alive", "creature_pacified", "hailed", "scanned_surface",
            "relay_repaired", "sample_collected", "sample_analyzed",
            "vault_powered", "beacon_recovered", "over", "won")}

        self.seed = seed
        self.rng = rng
        self.location = location
        self.visited = set(visited) | {location}
        self.inventory = inventory
        for key, room in self.rooms.items():
            room.items = restored.get(key, fresh.rooms[key].items)
        for key, found in {**numbers, **flags}.items():
            setattr(self, key, found)

    def _slot_path(self, slot: str, save_dir: Path | None = None) -> Path | None:
        if not slot or not all(c.isalnum() or c in "-_" for c in slot):
            return None
        return (save_dir or default_save_dir()) / f"{slot}.json"

    def _save(self, slot: str, save_dir: Path | None = None) -> str:
        path = self._slot_path(slot, save_dir)
        if path is None:
            return BAD_SLOT
        temp = None
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                    "w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False) as handle:
                temp = Path(handle.name)
                handle.write(json.dumps(self.to_dict(), indent=2) + "\n")
            os.replace(temp, path)
            return f"Session saved to slot '{path.stem}'."
        except OSError as exc:
            if temp is not None:
                temp.unlink(missing_ok=True)
            return f"Could not save session: {exc}"

    def _load(self, slot: str, save_dir: Path | None = None) -> str:
        path = self._slot_path(slot, save_dir)
        if path is None:
            return BAD_SLOT
        try:
            self.load_dict(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, RecursionError):
            return f"No valid save found for slot '{path.stem}'."
        return f"Loaded slot '{path.stem}'.\n\n" + self.look()


def colour_enabled(stream=None, no_colour: bool = False) -> bool:
    """ANSI colour only on a real terminal, honouring NO_COLOR and TERM=dumb."""
    if no_colour or os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("TERM", "") == "dumb":
        return False
    stream = stream if stream is not None else sys.stdout
    return bool(getattr(stream, "isatty", lambda: False)())


DEMO_SCRIPT = [
    "look", "crew", "status", "inventory", "scan", "hail",
    "go south", "go east", "away", "scan", "go east", "attack",
    "attack", "attack", "attack", "take beacon core", "away",
]


def run_demo(seed: int = 42) -> str:
    """A headless, deterministic scripted session (also the selftest)."""
    game = Game(seed=seed, colour=False)
    out = [game.banner()]
    for command in DEMO_SCRIPT:
        out.append(f"\n> {command}")
        out.append(game.handle(command))
        if game.over:
            break
    out.append(
        "\n[demo complete: "
        + ("mission accomplished" if game.won else "session ended")
        + f" in {game.turns} turns, health {game.health}, score {game.score()}]"
    )
    return "\n".join(out)


def selftest(seed: int = 42) -> bool:
    """Run the demo and verify the mission can be completed."""
    game = Game(seed=seed, colour=False)
    for command in DEMO_SCRIPT:
        game.handle(command)
    return game.won and game.beacon_recovered and game.health > 0
