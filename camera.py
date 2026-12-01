"""Horizontal follow camera for the wide demo stage."""


class Camera:
    def __init__(self, viewport_width):
        self.viewport_width = viewport_width
        self.x = 0.0

    def follow(self, target_x, world_width):
        wanted = target_x - self.viewport_width * 0.42
        self.x = max(0.0, min(world_width - self.viewport_width, wanted))

    def screen_x(self, world_x):
        return world_x - self.x

    def is_visible(self, world_x, world_width, viewport_width=None, padding=0):
        viewport_width = self.viewport_width if viewport_width is None else viewport_width
        left = self.screen_x(world_x - world_width / 2)
        right = self.screen_x(world_x + world_width / 2)
        return right >= -padding and left <= viewport_width + padding
