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
    def __init__(self, x, required_state, shutter_index):
        super().__init__(x, interaction_radius=72)
        self.required_state = required_state
        self.shutter_index = shutter_index
        self.activated = False

    def interact(self, time_state):
        if time_state != self.required_state:
            return False, f"This console only works in the {self.required_state.lower()}."
        if self.activated:
            return False, "This console is already active."
        self.activated = True
        return True, "Console activated. Checking the linked shutter..."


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
    PLATFORM_BOTTOM = 54
    PLATFORM_TOP = 80

    def __init__(self, x, floor_y):
        super().__init__(x, floor_y + 30, interaction_radius=82)
        self.floor_y = floor_y
        self.watered = False

    def interact(self, time_state):
        if time_state != "PAST":
            return False, "The seedling can only be watered in the past."
        if self.watered:
            return False, "The seedling is already watered."
        self.watered = True
        return True, "You water the seedling. A tree will grow in the present."

    @property
    def platform_bounds(self):
        half_width = self.PLATFORM_WIDTH / 2
        return (
            self.x - half_width,
            self.PLATFORM_BOTTOM,
            self.x + half_width,
            self.PLATFORM_TOP,
        )

    def reset(self):
        self.watered = False


class EvidenceClue(PuzzleObject):
    def __init__(self, x, stage_index, title, summary):
        super().__init__(x, y=68, interaction_radius=60)
        self.stage_index = stage_index
        self.title = title
        self.summary = summary
        self.collected = False

    def interact(self):
        if self.collected:
            return False, "This evidence has already been collected."
        self.collected = True
        return True, f"Evidence secured: {self.title}. {self.summary}"

    def reset(self):
        self.collected = False


class GuardRobot(PuzzleObject):
    WIDTH = 58
    HEIGHT = 68
    WRECK_WIDTH = 82
    WRECK_HEIGHT = 54

    def __init__(self, x, floor_y, patrol_left, patrol_right, speed=88):
        super().__init__(x, floor_y + self.HEIGHT / 2)
        self.floor_y = floor_y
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
            self.floor_y,
            self.x + half_width,
            self.floor_y + self.HEIGHT,
        )

    @property
    def wreckage_bounds(self):
        half_width = self.WRECK_WIDTH / 2
        return (
            self.start_x - half_width,
            self.floor_y,
            self.start_x + half_width,
            self.floor_y + self.WRECK_HEIGHT,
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
