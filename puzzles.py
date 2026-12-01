"""Small stateful objects used by the timeline puzzles."""


class PuzzleObject:
    def __init__(self, x, y=0, interaction_radius=62):
        self.x = float(x)
        self.y = float(y)
        self.interaction_radius = float(interaction_radius)

    def is_near(self, player):
        dx = player.x - self.x
        dy = player.y - self.y
        return dx * dx + dy * dy <= self.interaction_radius * self.interaction_radius


class SecurityConsole(PuzzleObject):
    def __init__(self, x, required_state, shutter_index, y=0):
        super().__init__(x, y=y, interaction_radius=90)
        self.required_state = required_state
        self.shutter_index = shutter_index
        self.activated = False

    def interact(self, time_state):
        if time_state != self.required_state:
            required_time = "과거" if self.required_state == "PAST" else "현재"
            return False, f"이 콘솔은 {required_time}에서만 작동합니다."
        if self.activated:
            return False, "이 콘솔은 이미 작동했습니다."
        self.activated = True
        return True, "콘솔을 작동했습니다. 연결된 셔터를 확인합니다."


class SecurityShutter(PuzzleObject):
    def __init__(self, bounds, console_index, requires_watered_tree=False, required_clue_index=None):
        x1, y1, x2, y2 = bounds
        super().__init__((x1 + x2) / 2, (y1 + y2) / 2)
        self.bounds = bounds
        self.console_index = console_index
        self.requires_watered_tree = requires_watered_tree
        self.required_clue_index = required_clue_index
        self.opened = False

    def can_open(self, console, tree, clue_collected=False):
        return (
            console.activated
            and (not self.requires_watered_tree or tree.watered)
            and (self.required_clue_index is None or clue_collected)
        )

    def open(self):
        if self.opened:
            return False
        self.opened = True
        return True


class CollapsedBridge(PuzzleObject):
    def __init__(self, x1, x2, floor_y):
        super().__init__((x1 + x2) / 2, floor_y)
        self.bounds = (x1, 0, x2, floor_y)

    def is_solid(self, time_state):
        return time_state == "PAST"


class TimeTree(PuzzleObject):
    PLATFORM_WIDTH = 200
    PLATFORM_THICKNESS = 26

    def __init__(self, x, floor_y, y=None, platform_top=None, platform_center_x=None, platform_width=None):
        super().__init__(x, floor_y + 30 if y is None else y, interaction_radius=90)
        self.floor_y = floor_y
        self.grown_platform_top = floor_y + 38 if platform_top is None else platform_top
        self.platform_center_x = float(x if platform_center_x is None else platform_center_x)
        self.platform_width = float(self.PLATFORM_WIDTH if platform_width is None else platform_width)
        self.watered = False

    def interact(self, time_state):
        if time_state != "PAST":
            return False, "묘목에 물을 주려면 과거로 이동해야 합니다."
        if self.watered:
            return False, "묘목에는 이미 물을 주었습니다."
        self.watered = True
        return True, "묘목에 물을 줬습니다. 현재로 이동하면 다음 발판까지 나무 다리가 자랍니다."

    @property
    def platform_bounds(self):
        half_width = self.platform_width / 2
        platform_top = self.grown_platform_top
        return (
            self.platform_center_x - half_width,
            platform_top - self.PLATFORM_THICKNESS,
            self.platform_center_x + half_width,
            platform_top,
        )

    def reset(self):
        self.watered = False


class EvidenceClue(PuzzleObject):
    def __init__(self, x, stage_index, title, summary, y=0):
        super().__init__(x, y=y, interaction_radius=74)
        self.stage_index = stage_index
        self.title = title
        self.summary = summary
        self.collected = False

    def interact(self):
        if self.collected:
            return False, "이 증거는 이미 확보했습니다."
        self.collected = True
        return True, f"증거 확보: {self.title}. {self.summary}"

    def reset(self):
        self.collected = False


class GuardRobot(PuzzleObject):
    WIDTH = 58
    HEIGHT = 68
    WRECK_WIDTH = 82
    WRECK_HEIGHT = 54

    def __init__(self, x, floor_y, patrol_left, patrol_right, speed=88, route_y=None):
        super().__init__(x, (floor_y if route_y is None else route_y) + self.HEIGHT / 2)
        self.floor_y = floor_y
        self.route_y = float(floor_y if route_y is None else route_y)
        self.start_x = float(x)
        self.patrol_left = float(patrol_left)
        self.patrol_right = float(patrol_right)
        self.speed = float(speed)
        self.direction = 1

    def update(self, dt):
        self.x += self.speed * self.direction * dt
        if self.x >= self.patrol_right:
            self.x = self.patrol_right
            self.direction = -1
        elif self.x <= self.patrol_left:
            self.x = self.patrol_left
            self.direction = 1

    @property
    def hazard_bounds(self):
        half_width = self.WIDTH / 2
        return (
            self.x - half_width,
            self.route_y,
            self.x + half_width,
            self.route_y + self.HEIGHT,
        )

    @property
    def wreckage_bounds(self):
        half_width = self.WRECK_WIDTH / 2
        return (
            self.start_x - half_width,
            self.route_y,
            self.start_x + half_width,
            self.route_y + self.WRECK_HEIGHT,
        )

    def overlaps_player(self, player):
        x1, y1, x2, y2 = self.hazard_bounds
        return (
            player.x - player.WIDTH / 2 < x2
            and player.x + player.WIDTH / 2 > x1
            and player.y - player.HEIGHT / 2 < y2
            and player.y + player.HEIGHT / 2 > y1
        )

    def reset(self):
        self.x = self.start_x
        self.direction = 1
