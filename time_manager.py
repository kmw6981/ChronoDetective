"""Past/present state and switch cooldown handling."""


class TimeManager:
    PAST = "PAST"
    PRESENT = "PRESENT"
    COOLDOWN_SECONDS = 1.5

    def __init__(self):
        self.state = self.PRESENT
        self.cooldown = 0.0
        self.last_switch_rejected = False

    def update(self, dt):
        self.cooldown = max(0.0, self.cooldown - dt)
        self.last_switch_rejected = False

    def switch(self, player, target_solids):
        if self.cooldown > 0:
            return False
        if player.is_blocked_by(target_solids):
            self.last_switch_rejected = True
            return False
        self.state = self.PAST if self.state == self.PRESENT else self.PRESENT
        self.cooldown = self.COOLDOWN_SECONDS
        return True

    @property
    def cooldown_ratio(self):
        return self.cooldown / self.COOLDOWN_SECONDS
