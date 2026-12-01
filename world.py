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
        (0, 1030, "자료 보관동", "과거 콘솔을 작동하고 다리를 건너세요."),
        (1030, 2030, "시간 온실", "과거에서 묘목에 물을 주고 이 구역의 셔터를 여세요."),
        (2030, WIDTH, "보안 구역", "현재 콘솔을 작동하고 순찰 로봇을 피하세요."),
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
            EvidenceClue(790, 0, "다리 점검 사진", "서쪽 다리는 10년 전 온전했습니다."),
            EvidenceClue(1810, 1, "생장 실험 기록", "과거의 급수 장치가 묘목의 성장에 필요합니다."),
            EvidenceClue(2700, 2, "순찰 경로 기록", "현재 로봇의 파손 흔적이 과거의 순찰 경로를 보여줍니다."),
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
                    message = "현재에서 시간의 나무가 자랐습니다. 연결된 셔터가 열렸습니다."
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
                    message += " 연결된 셔터가 열렸습니다."
            return changed, message

        console_index = next(
            (index for index, console in enumerate(self.consoles) if console.is_near(player)),
            None,
        )
        if console_index is None:
            return False, "근처에 조사할 대상이 없습니다."

        console = self.consoles[console_index]
        activated, message = console.interact(time_state)
        if not activated:
            return False, message
        opened = self._open_eligible_shutters()
        if console_index in self.open_doors:
            return True, f"콘솔 {console_index + 1}을 작동했습니다. 셔터가 열렸습니다."
        if self.shutters[console_index].requires_watered_tree:
            return True, "콘솔이 작동했습니다. 과거에서 묘목에 물을 주면 셔터가 열립니다."
        if opened:
            return True, "콘솔이 작동했습니다. 셔터가 열렸습니다."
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
