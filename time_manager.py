"""Past/present state and switch cooldown handling."""


class TimeManager:
    PAST = "PAST"
    PRESENT = "PRESENT"
    COOLDOWN_SECONDS = 1.5

    def __init__(self):
        self.state = self.PRESENT
        self.cooldown = 0.0
        self.last_switch_rejected = False
        self.last_switch_corrected = False

    def update(self, dt):
        self.cooldown = max(0.0, self.cooldown - dt)
        self.last_switch_rejected = False
        self.last_switch_corrected = False

    def switch(self, player, target_solids, bounds=None, min_y=0):
        self.last_switch_rejected = False
        self.last_switch_corrected = False
        if self.cooldown > 0:
            return False
        if not player.is_valid_position(player.x, player.y, target_solids, bounds, min_y):
            safe_position = player.find_nearest_safe_position(target_solids, bounds, min_y)
            if safe_position is None:
                self.last_switch_rejected = True
                return False
            player.x, player.y = safe_position
            player.vy = 0.0
            player.on_ground = False
            self.last_switch_corrected = True
        self.state = self.PAST if self.state == self.PRESENT else self.PRESENT
        self.cooldown = self.COOLDOWN_SECONDS
        return True

    @property
    def cooldown_ratio(self):
        return self.cooldown / self.COOLDOWN_SECONDS
