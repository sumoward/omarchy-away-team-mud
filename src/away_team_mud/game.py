"""Away Team MUD: an original, generic science-fiction text adventure.

No franchise characters, ships, terminology, text, or assets are used.
All names, places, and prose in this module were written for this project.
"""

from __future__ import annotations

import os
import random
import sys
from dataclasses import dataclass, field

__version__ = "0.1.0"

DIRECTIONS = {
    "n": "north", "north": "north",
    "s": "south", "south": "south",
    "e": "east", "east": "east",
    "w": "west", "west": "west",
    "u": "up", "up": "up",
    "d": "down", "down": "down",
}

HELP = """Commands:
  look (l)              Describe where you are
  go <direction>        Move: n, s, e, w (also north/south/east/west, up/down)
  n / s / e / w         Move directly
  scan                  Scan the area with your hand scanner
  hail                  Open a comm channel and hail whoever may answer
  away                  Beam to the planet surface (from the transporter room);
                        use it again on the surface to beam back
  attack                Attack a hostile creature here, if any
  take <item>           Pick up an item you can see
  inventory (i)         List what you are carrying
  crew                  List the away team
  status                Health, location, and mission progress
  help (?)              This help
  quit (q)              End the session"""


@dataclass
class Room:
    key: str
    name: str
    description: str
    exits: dict[str, str] = field(default_factory=dict)
    items: list[str] = field(default_factory=list)
    scan: str = ""


def build_world() -> dict[str, Room]:
    rooms = [
        Room(
            "bridge", "Bridge",
            "A quiet command deck. A wide viewscreen shows a rust-red planet "
            "turning slowly below. Consoles murmur; the captain's chair is empty "
            "because the captain is, for once, you.",
            {"south": "corridor", "east": "sickbay"},
            scan="Long-range scan: one temperate planet, breathable air, "
                 "faint artificial signals near the landing site.",
        ),
        Room(
            "corridor", "Corridor",
            "A curved corridor lit by soft strips of light. Doors hiss "
            "politely as crew members pass with purposeful strides.",
            {"north": "bridge", "south": "engineering", "east": "transporter"},
            scan="Shipboard scan: all decks nominal. Someone has left a "
                 "half-finished cup of tea on a wall ledge. Again.",
        ),
        Room(
            "sickbay", "Sickbay",
            "Beds, blinking monitors, and the reassuring smell of antiseptic. "
            "The doctor raises an eyebrow at you over a data slate.",
            {"west": "bridge"},
            items=["medkit"],
            scan="Medical scan: you are in acceptable shape. The doctor "
                 "suggests it stay that way.",
        ),
        Room(
            "engineering", "Engineering",
            "The engine core hums behind shielding, a steady heartbeat of "
            "light. The chief engineer wipes her hands and nods at you.",
            {"north": "corridor"},
            items=["spanner"],
            scan="Engineering scan: core stable, power reserves at 94%. "
                 "The chief says do not touch anything glowing.",
        ),
        Room(
            "transporter", "Transporter Room",
            "A raised platform with six glowing pads. The operator stands "
            "ready at the console, one hand hovering over the sliders.",
            {"west": "corridor"},
            scan="Transporter scan: landing site locked. Weather fair, "
                 "wind light, no storms within fifty kilometres.",
        ),
        Room(
            "surface", "Planet Surface",
            "Red dust, low scrub, and a sky the colour of weak tea. A ring "
            "of weathered standing stones marks the landing site. Something "
            "rustles in the scrub to the east.",
            {"east": "ruins", "north": "ridge"},
            items=["sample case"],
            scan="Surface scan: breathable air, trace minerals in the dust, "
                 "and a large warm-blooded life sign to the east.",
        ),
        Room(
            "ridge", "Rocky Ridge",
            "From the ridge you can see a dry riverbed winding toward "
            "distant mesas. The wind carries a faint, regular chiming.",
            {"south": "surface", "east": "ruins"},
            scan="Ridge scan: the chiming comes from the ruins. It is "
                 "metallic, regular, and probably not natural.",
        ),
        Room(
            "ruins", "Ruined Outpost",
            "Broken walls of pale stone. A dented beacon half-buried in "
            "dust still chimes, patient as a clock. Scrub rustles nearby.",
            {"west": "surface", "north": "ridge"},
            items=["beacon core"],
            scan="Ruins scan: the beacon is old, harmless, and still "
                 "transmitting a simple repeating greeting.",
        ),
    ]
    return {room.key: room for room in rooms}


CREW = [
    ("Captain Vale", "commanding officer (you, on a good day)"),
    ("Dr. Okafor", "chief medical officer, eyebrow specialist"),
    ("Chief Lindqvist", "chief engineer, guardian of the glowing things"),
    ("Ensign Park", "transporter operator, steady hands"),
    ("Lieutenant Reyes", "science officer, scanner enthusiast"),
]


class Game:
    """A deterministic, testable game session."""

    def __init__(self, seed: int = 42, colour: bool = False) -> None:
        self.rng = random.Random(seed)
        self.seed = seed
        self.colour = colour
        self.rooms = build_world()
        self.location = "bridge"
        self.health = 100
        self.inventory: list[str] = ["hand scanner", "communicator"]
        self.creature_health = 30
        self.creature_alive = True
        self.hailed = False
        self.scanned_surface = False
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
        return (
            f"{title}  (seed {self.seed})\n"
            "An original text adventure of starships and strange planets.\n"
            "Type 'help' for commands.\n\n" + self.look()
        )

    def look(self) -> str:
        room = self.rooms[self.location]
        lines = [self._paint(room.name, "1;33"), room.description]
        if room.items:
            lines.append("You can see: " + ", ".join(room.items) + ".")
        if self.location == "ruins" and self.creature_alive:
            lines.append(
                self._paint(
                    "A shaggy, six-legged creature watches you from the "
                    "scrub, unimpressed.", "31"))
        exits = ", ".join(sorted(room.exits)) or "none"
        lines.append(f"Exits: {exits}.")
        return "\n".join(lines)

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
            return self.look()
        if verb in DIRECTIONS:
            return self._move(DIRECTIONS[verb])
        if verb in ("go", "move", "walk"):
            if rest in DIRECTIONS:
                return self._move(DIRECTIONS[rest])
            return "Go where? Try: go n, go south, go east, go west."
        if verb == "scan":
            return self._scan()
        if verb == "hail":
            return self._hail()
        if verb == "away":
            return self._away()
        if verb in ("attack", "fight", "hit"):
            return self._attack()
        if verb in ("take", "get", "pick"):
            return self._take(rest.removeprefix("up ").strip())
        if verb in ("inventory", "i", "inv"):
            if not self.inventory:
                return "You are carrying nothing but optimism."
            return "Carrying: " + ", ".join(self.inventory) + "."
        if verb == "crew":
            return "Away team roster:\n" + "\n".join(
                f"  {name} — {role}" for name, role in CREW)
        if verb == "status":
            return self._status()
        return (f"Unknown command: '{verb}'. "
                "Type 'help' for the list of commands.")

    def _move(self, direction: str) -> str:
        room = self.rooms[self.location]
        target = room.exits.get(direction)
        if target is None:
            return f"You cannot go {direction} from here."
        self.location = target
        return self.look()

    def _scan(self) -> str:
        room = self.rooms[self.location]
        if self.location in ("surface", "ridge", "ruins"):
            self.scanned_surface = True
        return room.scan or "Scan complete: nothing unusual."

    def _hail(self) -> str:
        self.hailed = True
        if self.location in ("surface", "ridge", "ruins"):
            return ("You hail the ship. Ensign Park answers at once: "
                    "\"Channel open, Captain. We have your signal.\"")
        if self.location == "bridge":
            return ("You hail the planet. After a pause, the old beacon "
                    "answers with its patient, repeating greeting.")
        return ("You open a channel. The bridge replies: "
                "\"Go ahead, Captain.\"")

    def _away(self) -> str:
        if self.location == "transporter":
            self.location = "surface"
            return ("The world dissolves into light and reassembles as red "
                    "dust and weak-tea sky.\n\n" + self.look())
        if self.location in ("surface", "ridge", "ruins"):
            self.location = "transporter"
            note = ""
            if self.beacon_recovered:
                self.won = True
                self.over = True
                note = ("\n\nMission complete: the beacon core is aboard, "
                        "the crew is safe, and the doctor only raises one "
                        "eyebrow. Well done, Captain.")
            return ("You signal the ship, and it folds back around "
                    "you.\n\n" + self.look() + note)
        return ("You need the transporter room for that. "
                "It is east of the corridor.")

    def _attack(self) -> str:
        if self.location != "ruins" or not self.creature_alive:
            return "There is nothing here that needs attacking."
        damage = self.rng.randint(8, 16)
        self.creature_health -= damage
        if self.creature_health <= 0:
            self.creature_alive = False
            return (f"You wave your arms and shout. The creature, deeply "
                    f"offended, lumbers away into the scrub. "
                    f"(It took {damage} points of discouragement.)")
        bite = self.rng.randint(3, 9)
        self.health -= bite
        text = (f"You discourage the creature for {damage} points. "
                f"It nips you for {bite}. Health: {self.health}.")
        if self.health <= 0:
            self.over = True
            text += ("\nEverything goes dark. Dr. Okafor will have words "
                     "about this. (Session over.)")
        return text

    def _take(self, item: str) -> str:
        room = self.rooms[self.location]
        if not item:
            return "Take what? Name an item you can see."
        match = next((i for i in room.items if item in i), None)
        if match is None:
            return f"There is no '{item}' here."
        room.items.remove(match)
        self.inventory.append(match)
        if match == "beacon core":
            self.beacon_recovered = True
            return ("You lift the beacon core. It chimes once, softly, "
                    "like it approves. Beam back with 'away' to finish "
                    "the mission.")
        return f"You take the {match}."

    def _status(self) -> str:
        room = self.rooms[self.location]
        mission = (
            "beacon core recovered — beam back to finish"
            if self.beacon_recovered else
            "investigate the signal on the planet surface")
        return (f"Health: {self.health}/100\n"
                f"Location: {room.name}\n"
                f"Turns taken: {self.turns}\n"
                f"Mission: {mission}")


def colour_enabled(stream=None, no_colour: bool = False) -> bool:
    """ANSI colour only on a real terminal, honouring NO_COLOR."""
    if no_colour or os.environ.get("NO_COLOR") is not None:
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
    out.append("\n[demo complete: "
               + ("mission accomplished" if game.won else "session ended")
               + f" in {game.turns} turns, health {game.health}]")
    return "\n".join(out)


def selftest(seed: int = 42) -> bool:
    """Run the demo and verify the mission can be completed."""
    game = Game(seed=seed, colour=False)
    for command in DEMO_SCRIPT:
        game.handle(command)
    return game.won and game.beacon_recovered and game.health > 0
