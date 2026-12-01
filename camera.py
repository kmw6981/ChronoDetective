"""Two-axis follow camera for the large platform maps."""

import math


class Camera:
    FOLLOW_SPEED = 8.0

    def __init__(self, viewport_width, viewport_height):
        self.viewport_width = viewport_width
        self.viewport_height = viewport_height
        self.x = 0.0
        self.y = 0.0
        self.initialized = False

    def follow(self, target_x, target_y, world_width, world_height, dt=None):
        wanted_x = target_x - self.viewport_width * 0.42
        wanted_y = target_y - self.viewport_height * 0.42
        wanted_x = max(0.0, min(max(0, world_width - self.viewport_width), wanted_x))
        wanted_y = max(0.0, min(max(0, world_height - self.viewport_height), wanted_y))
        if dt is None or not self.initialized:
            self.x, self.y = wanted_x, wanted_y
            self.initialized = True
            return
        blend = 1.0 - math.exp(-self.FOLLOW_SPEED * dt)
        self.x += (wanted_x - self.x) * blend
        self.y += (wanted_y - self.y) * blend

    def screen_x(self, world_x):
        return world_x - self.x

    def screen_y(self, world_y):
        return world_y - self.y

    def is_visible(self, world_x, world_y, width, height, padding=0):
        left = world_x - width / 2 - self.x
        right = world_x + width / 2 - self.x
        bottom = world_y - height / 2 - self.y
        top = world_y + height / 2 - self.y
        return (
            right >= -padding and left <= self.viewport_width + padding
            and top >= -padding and bottom <= self.viewport_height + padding
        )
