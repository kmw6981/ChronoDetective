"""The demo room's aligned past and present geometry."""


class DemoWorld:
    FLOOR_Y = 42
    GAP_LEFT = 390
    GAP_RIGHT = 548
    SWITCH_X = 272
    DOOR = (800, FLOOR_Y, 824, 218)
    EXIT_X = 910

    def solids(self, time_state, door_open):
        ground = [(0, 0, self.GAP_LEFT, self.FLOOR_Y), (self.GAP_RIGHT, 0, 960, self.FLOOR_Y)]
        if time_state == "PAST":
            ground.append((self.GAP_LEFT, 0, self.GAP_RIGHT, self.FLOOR_Y))
        if not door_open:
            ground.append(self.DOOR)
        return ground
