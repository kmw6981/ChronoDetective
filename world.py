"""The demo room's aligned past and present geometry."""

from puzzles import (
    CollapsedBridge,
    EvidenceClue,
    GuardRobot,
    SecurityConsole,
    SecurityShutter,
    TimeTree,
)
from tile_map import TileMap


class DemoWorld:
    WIDTH = 3200
    HEIGHT = 540
    FLOOR_Y = 42
    GAPS = ((390, 548), (1320, 1480), (2220, 2400))
    SWITCHES = (272, 1645, 2580)
    CONSOLE_STATES = ("PAST", "PAST", "PRESENT")
    # Three connected puzzle stages. Each ends at the shutter that gates it.
    STAGES = (
        (0, 1030, "ARCHIVE BRIDGE", "Activate the past console and cross the bridge."),
        (1030, 2030, "TIME TREE", "Water the seedling in the past to unlock this shutter."),
        (2030, WIDTH, "ROBOT SECURITY", "Use the present console and avoid the patrol robot."),
    )
    DOORS = (
        (930, FLOOR_Y, 1030, 218),
        (1930, FLOOR_Y, 2030, 218),
        (2780, FLOOR_Y, 2880, 218),
    )
    EXIT_X = 3090

    def __init__(self):
        self.bridges = [CollapsedBridge(left, right, self.FLOOR_Y) for left, right in self.GAPS]
        self.consoles = [
            SecurityConsole(x, state, index)
            for index, (x, state) in enumerate(zip(self.SWITCHES, self.CONSOLE_STATES))
        ]
        self.shutters = [
            SecurityShutter(
                bounds,
                index,
                requires_watered_tree=index == 1,
                required_clue_index=index,
            )
            for index, bounds in enumerate(self.DOORS)
        ]
        self.time_tree = TimeTree(1400, self.FLOOR_Y)
        self.clues = [
            EvidenceClue(790, 0, "Bridge inspection photo", "The western bridge was intact ten years ago."),
            EvidenceClue(1810, 1, "Growth experiment log", "The seedling responds to the past's water supply."),
            EvidenceClue(2700, 2, "Patrol route record", "The robot's current shell marks its old patrol route."),
        ]
        self.guard_robot = GuardRobot(2500, self.FLOOR_Y, 2460, 2550)
        self.open_doors = set()
        self.tile_map = TileMap(self)

    @property
    def floor_segments(self):
        segments = []
        start = 0
        for gap_left, gap_right in self.GAPS:
            segments.append((start, 0, gap_left, self.FLOOR_Y))
            start = gap_right
        segments.append((start, 0, self.WIDTH, self.FLOOR_Y))
        return segments

    def stage_index_at(self, x):
        for index, (_, stage_end, _, _) in enumerate(self.STAGES):
            if x < stage_end or index == len(self.STAGES) - 1:
                return index
        return len(self.STAGES) - 1

    def update(self, dt):
        self.guard_robot.update(dt)

    def interact(self, player, time_state):
        if self.time_tree.is_near(player):
            changed, message = self.time_tree.interact(time_state)
            if changed:
                opened = self._open_eligible_shutters()
                if opened:
                    message = "The tree grows in the present. The linked shutter opens."
            return changed, message

        clue_index = next(
            (index for index, clue in enumerate(self.clues) if clue.is_near(player)),
            None,
        )
        if clue_index is not None:
            changed, message = self.clues[clue_index].interact()
            if changed:
                opened = self._open_eligible_shutters()
                if opened:
                    message += " The linked shutter opens."
            return changed, message

        console_index = next(
            (index for index, console in enumerate(self.consoles) if console.is_near(player)),
            None,
        )
        if console_index is None:
            return False, "No console or time seedling nearby."

        console = self.consoles[console_index]
        activated, message = console.interact(time_state)
        if not activated:
            return False, message
        opened = self._open_eligible_shutters()
        if console_index in self.open_doors:
            return True, f"Console {console_index + 1} activated. The shutter opens."
        if self.shutters[console_index].requires_watered_tree:
            return True, "Console active. Water the seedling in the past to unlock the shutter."
        if opened:
            return True, "Console activated. The shutter opens."
        return True, message

    def _open_eligible_shutters(self):
        newly_opened = []
        for index, shutter in enumerate(self.shutters):
            console = self.consoles[index]
            clue_collected = (
                shutter.required_clue_index is None
                or self.clues[shutter.required_clue_index].collected
            )
            if shutter.can_open(console, self.time_tree, clue_collected) and shutter.open():
                self.open_doors.add(index)
                newly_opened.append(index)
        return newly_opened

    def robot_hits(self, player, time_state):
        return time_state == "PAST" and self.guard_robot.overlaps_player(player)

    def reset(self):
        self.open_doors.clear()
        self.time_tree.reset()
        self.guard_robot.reset()
        for clue in self.clues:
            clue.reset()
        for console in self.consoles:
            console.activated = False
        for shutter in self.shutters:
            shutter.opened = False

    def solids(self, time_state, open_doors=None):
        open_doors = self.open_doors if open_doors is None else open_doors
        return self.tile_map.solids(time_state, open_doors)
