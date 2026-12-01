"""Time-aware collision geometry and camera-cropped platform tiles."""


class TileMap:
    TILE_WIDTH = 220

    def __init__(self, world):
        self.world = world

    def solids(self, time_state, open_doors):
        world = self.world
        boxes = list(world.floor_segments)
        boxes.extend(world.PLATFORMS)
        if time_state == "PAST" and world.clues[0].collected:
            boxes.extend(world.HIDDEN_PLATFORMS)
        boxes.extend(
            bridge.bounds for bridge in world.bridges if bridge.is_solid(time_state)
        )
        if time_state == "PRESENT" and world.time_tree.watered:
            boxes.append(world.time_tree.platform_bounds)
        # Keep the powered lift as a parked, same-height landing in the past.
        # It only moves in the present, so time shifts cannot change its level.
        if world.clockwork_lift is not None and world.generator.powered:
            boxes.append(world.clockwork_lift.bounds)
        boxes.extend(
            shutter.bounds
            for index, shutter in enumerate(world.shutters)
            if index not in open_doors
        )
        if time_state == "PRESENT":
            boxes.append(world.guard_robot.wreckage_bounds)
        return boxes

    def surface_height_at(self, world_x):
        """Return the top of the highest walkable surface beneath an object."""
        surfaces = self.world.floor_segments + list(self.world.PLATFORMS)
        heights = [top for left, _, right, top in surfaces if left <= world_x <= right]
        return max(heights, default=self.world.FLOOR_Y)

    def visible_platform_tiles(self, camera_x, camera_y, viewport_width, viewport_height, time_state=None):
        """Yield visible floor and raised platform chunks with their top heights."""
        viewport_right = camera_x + viewport_width
        viewport_bottom = camera_y
        viewport_top = camera_y + viewport_height
        platforms = tuple(self.world.floor_segments) + self.world.PLATFORMS
        if time_state == "PAST" and self.world.clues[0].collected:
            platforms += self.world.HIDDEN_PLATFORMS
        for x1, y1, x2, y2 in platforms:
            if y2 < viewport_bottom - 90 or y1 > viewport_top + 90:
                continue
            first_index = max(0, int((camera_x - x1) // self.TILE_WIDTH))
            tile_x = x1 + first_index * self.TILE_WIDTH
            while tile_x < x2 and tile_x <= viewport_right:
                width = min(self.TILE_WIDTH, x2 - tile_x)
                if tile_x + width >= camera_x:
                    yield tile_x, y1, width, y2
                tile_x += self.TILE_WIDTH
