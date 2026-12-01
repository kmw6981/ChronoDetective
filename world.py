"""The demo room's aligned past and present geometry."""


class DemoWorld:
    WIDTH = 3200
    HEIGHT = 540
    FLOOR_Y = 42
    GAPS = ((390, 548), (1320, 1480), (2220, 2400))
    SWITCHES = (272, 1645, 2580)
    CONSOLE_STATES = ("PAST", "PAST", "PRESENT")
    # Three connected puzzle stages. Each ends at the shutter that gates it.
    STAGES = (
        (0, 1030, "ARCHIVE BRIDGE", "Shift to the past and activate the console."),
        (1030, 2030, "COLLAPSED LAB", "Cross the bridge in the past, then open the shutter."),
        (2030, WIDTH, "POWER RESTORATION", "Use the present console to reach the exit."),
    )
    DOORS = (
        (930, FLOOR_Y, 1030, 218),
        (1930, FLOOR_Y, 2030, 218),
        (2780, FLOOR_Y, 2880, 218),
    )
    EXIT_X = 3090

    @property
    def floor_segments(self):
        segments = []
        start = 0
        for gap_left, gap_right in self.GAPS:
            segments.append((start, 0, gap_left, self.FLOOR_Y))
            start = gap_right
        segments.append((start, 0, self.WIDTH, self.FLOOR_Y))
        return segments

    def stage_index_at(self, x):
        for index, (_, stage_end, _, _) in enumerate(self.STAGES):
            if x < stage_end or index == len(self.STAGES) - 1:
                return index
        return len(self.STAGES) - 1

    def solids(self, time_state, open_doors):
        ground = list(self.floor_segments)
        if time_state == "PAST":
            ground.extend((left, 0, right, self.FLOOR_Y) for left, right in self.GAPS)
        ground.extend(door for index, door in enumerate(self.DOORS) if index not in open_doors)
        return ground
