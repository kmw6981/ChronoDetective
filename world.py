"""Three separate, tall maps and their time-shift puzzle state."""

from puzzles import (
    ClockworkLift, CollapsedBridge, EvidenceClue, GuardRobot, SecurityConsole,
    SecurityShutter, TimeGenerator, TimeTree, WaterwheelValve,
)
from tile_map import TileMap


MAPS = (
    {
        "name": "자료 보관동", "objective": "과거 다리를 건너 발전기를 고치고, 현재 승강기를 타세요.",
        "width": 5000, "height": 1700, "floor": 64, "spawn": (110, 88),
        "gaps": ((430, 590), (1460, 1640), (2320, 2480)),
        "platforms": (
            (590, 900, 110), (860, 1160, 176), (1120, 1420, 242), (1380, 1500, 308),
            (1680, 1940, 374), (1900, 2200, 440), (2160, 2460, 506), (2420, 2720, 572),
            (2680, 2960, 638), (2920, 3160, 704), (3140, 3400, 770), (3380, 3640, 836),
            (3620, 3880, 770), (3860, 4120, 704), (4100, 4970, 638),
        ),
        "generator": (1280, 282), "lift": (1590, 308, 374, 190, 48),
        "console": (2500, 612, "PAST"), "clue": (2240, 532, "파손된 다리 도면", "당시 설계도에는 동쪽 통로가 연결되어 있습니다."),
        "tree": None, "robot": None,
    },
    {
        "name": "시간 온실", "objective": "과거에서 수차를 열고 묘목에 물을 준 뒤, 현재 나무 다리를 건너세요.",
        "width": 5200, "height": 1800, "floor": 64, "spawn": (110, 88),
        "gaps": ((570, 760), (1760, 1980), (2810, 2980)),
        "bridge_gaps": ((570, 760), (2810, 2980)),
        "platforms": (
            (420, 760, 110), (720, 1040, 176), (1000, 1330, 242), (1290, 1620, 308),
            (1600, 1760, 374), (1980, 2280, 440), (2250, 2550, 506), (2520, 2820, 572),
            (2790, 3090, 638), (3060, 3360, 572), (3330, 3610, 506), (3590, 3860, 440),
            (3840, 4110, 374), (4090, 4360, 440), (4340, 5170, 506),
        ),
        "waterwheel": (1450, 340),
        "console": (2820, 718, "PAST"), "clue": (2550, 664, "생장 실험 기록", "급수 장치의 시간 동기화 기록이 남아 있습니다."),
        # Only the present-era grown tree provides a bridge across this gap.
        "tree": (1720, 64, 424, 464, 1820, 320),
        "tree_bridge_end": 1980, "robot": None,
    },
    {
        "name": "보안 구역", "objective": "로봇 순찰로를 지나 과거 발전기를 복구하고, 현재 승강기와 콘솔을 사용하세요.",
        "width": 5600, "height": 2100, "floor": 64, "spawn": (110, 88),
        # The long central pit forces the player onto the raised route with the robot.
        "gaps": ((510, 690), (820, 2010), (3000, 3180)),
        "bridge_gaps": ((510, 690), (3000, 3180)),
        "platforms": (
            (690, 850, 110), (820, 1160, 176), (1130, 1470, 242), (1440, 1740, 308),
            (1710, 2010, 374), (1980, 2280, 440), (2250, 2550, 506), (2520, 2820, 572),
            (2790, 2890, 638), (3120, 3360, 704), (3630, 3900, 836), (3890, 4150, 770),
            (4140, 4400, 704), (4390, 4650, 638), (4640, 5570, 572),
        ),
        "hidden_platforms": ((3360, 3630, 770),), "clue_state": "PRESENT",
        "generator": (2640, 610), "lift": (3000, 638, 704, 220, 46),
        "console": (3780, 900, "PRESENT"), "clue": (3200, 750, "시간 사진 기록", "현재에 촬영한 사진이 과거의 숨은 통로를 기록합니다."),
        "tree": None, "robot": (980, 64, 900, 1120, 105),
    },
)


class DemoWorld:
    MAPS = MAPS
    STAGES = tuple((0, item["width"], item["name"], item["objective"]) for item in MAPS)

    def __init__(self):
        self.map_index = 0
        self._load_map(0)

    def _load_map(self, index):
        self.map_index = index
        data = self.MAPS[index]
        self.WIDTH = data["width"]
        self.HEIGHT = data["height"]
        self.FLOOR_Y = data["floor"]
        self.spawn = data["spawn"]
        self.GAPS = data["gaps"]
        self.TREE_BRIDGE_END_X = data.get("tree_bridge_end")
        self.EXIT_Y = data["platforms"][-1][2]
        self.tree_bridge_crossed = False
        self.PLATFORMS = tuple((x1, y, x2, y + 26) for x1, x2, y in data["platforms"])
        self.HIDDEN_PLATFORMS = tuple(
            (x1, y, x2, y + 26) for x1, x2, y in data.get("hidden_platforms", ())
        )
        self.hidden_path_crossed = False
        self.EXIT_X = self.WIDTH - 90
        door_left = self.WIDTH - 430
        self.DOORS = ((door_left, self.EXIT_Y, door_left + 90, self.EXIT_Y + 190),)
        bridge_gaps = data.get("bridge_gaps", self.GAPS)
        self.bridges = [CollapsedBridge(left, right, self.FLOOR_Y) for left, right in bridge_gaps]
        self.generator = TimeGenerator(*data["generator"]) if data.get("generator") else TimeGenerator(-10000)
        self.waterwheel = WaterwheelValve(*data["waterwheel"]) if data.get("waterwheel") else WaterwheelValve(-10000)
        lift = data.get("lift")
        self.clockwork_lift = ClockworkLift(*lift) if lift else None
        self.lift_used = False
        console_x, console_y, console_state = data["console"]
        self.consoles = [SecurityConsole(console_x, console_state, 0, console_y)]
        self.shutters = [SecurityShutter(
            self.DOORS[0], 0,
            requires_watered_tree=data["tree"] is not None,
            required_clue_index=0,
            requires_generator=data.get("generator") is not None,
        )]
        self.time_tree = TimeTree(*data["tree"]) if data["tree"] else TimeTree(-10000, self.FLOOR_Y)
        self.tile_map = TileMap(self)
        clue_x, _clue_y, clue_title, clue_summary = data["clue"]
        clue_surface = self.tile_map.surface_height_at(clue_x)
        self.clues = [EvidenceClue(
            clue_x, index, clue_title, clue_summary, clue_surface + 32,
            required_state=data.get("clue_state"),
        )]
        if data["robot"]:
            robot_data = data["robot"]
            robot_route_y = self.tile_map.surface_height_at(robot_data[0])
            self.guard_robot = GuardRobot(*robot_data, route_y=robot_route_y)
        else:
            self.guard_robot = GuardRobot(-10000, self.FLOOR_Y, -10000, -10000)
        self.open_doors = set()

    @property
    def floor_segments(self):
        segments = []
        start = 0
        for gap_left, gap_right in self.GAPS:
            segments.append((start, 0, gap_left, self.FLOOR_Y))
            start = gap_right
        segments.append((start, 0, self.WIDTH, self.FLOOR_Y))
        return segments

    def stage_index_at(self, _x):
        return self.map_index

    def update(self, dt, player=None, time_state=None):
        self.guard_robot.update(dt)
        if self.clockwork_lift is not None:
            lift_running = self.generator.powered and time_state == "PRESENT"
            self.clockwork_lift.update(dt, lift_running)
            if player is not None and lift_running:
                self.clockwork_lift.carry_player(player)
                if player.on_ground and abs(player.y - player.HEIGHT / 2 - self.clockwork_lift.y) <= 4:
                    self.lift_used = True
        if (
            self.map_index == 2 and self.clues[0].collected and time_state == "PAST"
            and player is not None and player.x >= 3630
        ):
            self.hidden_path_crossed = True

    def interact(self, player, time_state):
        if self.generator.x > -1000 and self.generator.is_near(player):
            changed, message = self.generator.interact(time_state)
            if changed:
                self._open_eligible_shutters()
            return changed, message
        if self.waterwheel.x > -1000 and self.waterwheel.is_near(player):
            changed, message = self.waterwheel.interact(time_state)
            return changed, message
        if self.time_tree.x > -1000 and self.time_tree.is_near(player):
            if self.waterwheel.x > -1000 and not self.waterwheel.opened:
                return False, "먼저 과거에서 수차 밸브를 열어 급수로를 연결하세요."
            changed, message = self.time_tree.interact(time_state)
            if changed:
                self._open_eligible_shutters()
            return changed, message
        clue = self.clues[0]
        if clue.is_near(player):
            changed, message = clue.interact(time_state)
            if changed and self.HIDDEN_PLATFORMS:
                message += " 과거로 전환하면 사진에 찍힌 숨은 발판이 나타납니다."
            self._open_eligible_shutters()
            if changed and 0 in self.open_doors:
                message += " 보안 셔터가 열렸습니다."
            return changed, message
        console = self.consoles[0]
        if not console.is_near(player):
            return False, "근처에 조사할 대상이 없습니다."
        activated, message = console.interact(time_state)
        if activated:
            self._open_eligible_shutters()
            if 0 in self.open_doors:
                message = "콘솔과 증거 확인을 마쳤습니다. 셔터가 열렸습니다."
            elif self.shutters[0].requires_watered_tree:
                message = "콘솔이 작동했습니다. 과거에서 묘목에 물을 주세요."
        return activated, message

    def _open_eligible_shutters(self):
        clue_collected = self.clues[0].collected
        if self.shutters[0].can_open(self.consoles[0], self.time_tree, clue_collected, self.generator):
            if self.shutters[0].open():
                self.open_doors.add(0)

    def robot_hits(self, player, time_state):
        return self.map_index == 2 and time_state == "PAST" and self.guard_robot.overlaps_player(player)

    def next_map(self):
        if self.map_index >= len(self.MAPS) - 1:
            return False
        self._load_map(self.map_index + 1)
        return True

    def reset(self):
        self._load_map(0)

    def restart_current(self):
        """Reload this map's puzzle state and return the player to its spawn."""
        self._load_map(self.map_index)

    def solids(self, time_state, open_doors=None):
        open_doors = self.open_doors if open_doors is None else open_doors
        return self.tile_map.solids(time_state, open_doors)
