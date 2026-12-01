"""Player movement and platform collision for the demo room."""

import heapq


class Player:
    WIDTH = 32
    HEIGHT = 48
    SPEED = 250.0
    JUMP_SPEED = 520.0
    GRAVITY = 1450.0

    def __init__(self, x=110, y=74):
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.left = False
        self.right = False
        self.jump_requested = False
        self.on_ground = False
        self.animation_time = 0.0
        self.air_time = 0.0
        self.moving = False
        self.facing_left = False

    def request_jump(self):
        self.jump_requested = True

    def update(self, dt, solids, bounds):
        self.animation_time += dt
        self.vx = (int(self.right) - int(self.left)) * self.SPEED
        if self.vx != 0:
            self.facing_left = self.vx < 0
        previous_x = self.x
        self.x += self.vx * dt
        self.x = max(bounds[0] + self.WIDTH / 2, min(bounds[1] - self.WIDTH / 2, self.x))
        if self.is_blocked_by(solids):
            if self.vx > 0:
                for x1, y1, x2, y2 in solids:
                    if self.y - self.HEIGHT / 2 < y2 and self.y + self.HEIGHT / 2 > y1:
                        if previous_x + self.WIDTH / 2 <= x1:
                            self.x = min(self.x, x1 - self.WIDTH / 2)
            elif self.vx < 0:
                for x1, y1, x2, y2 in solids:
                    if self.y - self.HEIGHT / 2 < y2 and self.y + self.HEIGHT / 2 > y1:
                        if previous_x - self.WIDTH / 2 >= x2:
                            self.x = max(self.x, x2 + self.WIDTH / 2)

        if self.jump_requested and self.on_ground:
            self.vy = self.JUMP_SPEED
            self.on_ground = False
        self.jump_requested = False

        previous_bottom = self.y - self.HEIGHT / 2
        self.vy -= self.GRAVITY * dt
        self.y += self.vy * dt
        self.on_ground = False

        if self.vy <= 0:
            for x1, y1, x2, y2 in solids:
                overlaps_x = self.x + self.WIDTH / 2 > x1 and self.x - self.WIDTH / 2 < x2
                platform_top = y2
                new_bottom = self.y - self.HEIGHT / 2
                if overlaps_x and previous_bottom >= platform_top and new_bottom <= platform_top:
                    self.y = platform_top + self.HEIGHT / 2
                    self.vy = 0.0
                    self.on_ground = True
        self.moving = abs(self.x - previous_x) > 0.1
        self.air_time = 0.0 if self.on_ground else self.air_time + dt

    def animation_frame(self):
        if not self.on_ground:
            return "jump", min(int(self.air_time * 10), 6)
        if self.moving:
            return "walk", int(self.animation_time * 12) % 7
        return "idle", int(self.animation_time * 2.5) % 6

    def is_blocked_by(self, solids):
        left = self.x - self.WIDTH / 2
        right = self.x + self.WIDTH / 2
        bottom = self.y - self.HEIGHT / 2
        top = self.y + self.HEIGHT / 2
        return any(left < x2 and right > x1 and bottom < y2 and top > y1 for x1, y1, x2, y2 in solids)

    def is_valid_position(self, x, y, solids, bounds=None, min_y=0):
        if y < min_y:
            return False
        if bounds is not None:
            if x - self.WIDTH / 2 < bounds[0] or x + self.WIDTH / 2 > bounds[1]:
                return False
        left = x - self.WIDTH / 2
        right = x + self.WIDTH / 2
        bottom = y - self.HEIGHT / 2
        top = y + self.HEIGHT / 2
        return not any(
            left < x2 and right > x1 and bottom < y2 and top > y1
            for x1, y1, x2, y2 in solids
        )

    def find_nearest_safe_position(self, solids, bounds=None, min_y=0):
        """Find a nearby collision-free position, preferring supported ground."""
        was_grounded = self.on_ground
        start_x, start_y = self.x, self.y
        frontier = [(0.0, start_x, start_y)]
        visited = set()
        examined = 0

        while frontier and examined < 128:
            distance, x, y = heapq.heappop(frontier)
            key = (round(x, 2), round(y, 2))
            if key in visited:
                continue
            visited.add(key)
            examined += 1

            overlaps = [
                rect for rect in solids
                if self._overlaps_at(x, y, rect)
            ]
            if not overlaps:
                if self.is_valid_position(x, y, solids, bounds, min_y):
                    if not was_grounded or self._has_support(x, y, solids):
                        return x, y
                continue

            for x1, y1, x2, y2 in overlaps:
                candidates = (
                    (x1 - self.WIDTH / 2 - 1, y),
                    (x2 + self.WIDTH / 2 + 1, y),
                    (x, y1 - self.HEIGHT / 2 - 1),
                    (x, y2 + self.HEIGHT / 2 + 1),
                )
                for next_x, next_y in candidates:
                    if next_y < min_y:
                        continue
                    if bounds is not None and (
                        next_x - self.WIDTH / 2 < bounds[0]
                        or next_x + self.WIDTH / 2 > bounds[1]
                    ):
                        continue
                    next_key = (round(next_x, 2), round(next_y, 2))
                    if next_key in visited:
                        continue
                    next_distance = (next_x - start_x) ** 2 + (next_y - start_y) ** 2
                    heapq.heappush(frontier, (next_distance, next_x, next_y))
        return None

    def _has_support(self, x, y, solids):
        player_bottom = y - self.HEIGHT / 2
        player_left = x - self.WIDTH / 2
        player_right = x + self.WIDTH / 2
        return any(
            player_right > x1
            and player_left < x2
            and abs(player_bottom - y2) <= 2
            for x1, _, x2, y2 in solids
        )

    def _overlaps_at(self, x, y, rect):
        x1, y1, x2, y2 = rect
        return (
            x - self.WIDTH / 2 < x2
            and x + self.WIDTH / 2 > x1
            and y - self.HEIGHT / 2 < y2
            and y + self.HEIGHT / 2 > y1
        )
