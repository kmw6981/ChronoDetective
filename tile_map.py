"""Time-aware collision geometry and camera-cropped floor drawing data."""


class TileMap:
    TILE_WIDTH = 220

    def __init__(self, world):
        self.world = world

    def solids(self, time_state, open_doors):
        world = self.world
        boxes = list(world.floor_segments)
        boxes.extend(
            bridge.bounds for bridge in world.bridges if bridge.is_solid(time_state)
        )
        if time_state == "PRESENT" and world.time_tree.watered:
            boxes.append(world.time_tree.platform_bounds)
        boxes.extend(
            shutter.bounds
            for index, shutter in enumerate(world.shutters)
            if index not in open_doors
        )
        if time_state == "PRESENT":
            boxes.append(world.guard_robot.wreckage_bounds)
        return boxes

    def visible_floor_tiles(self, camera_x, viewport_width):
        """Yield only the floor chunks intersecting the horizontal viewport."""
        viewport_right = camera_x + viewport_width
        for x1, _, x2, _ in self.world.floor_segments:
            first_index = max(0, int((camera_x - x1) // self.TILE_WIDTH))
            tile_x = x1 + first_index * self.TILE_WIDTH
            while tile_x < x2 and tile_x <= viewport_right:
                width = min(self.TILE_WIDTH, x2 - tile_x)
                if tile_x + width >= camera_x:
                    yield tile_x, width
                tile_x += self.TILE_WIDTH
