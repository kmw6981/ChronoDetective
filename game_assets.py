"""Bitmap assets used by the scrolling demo stage."""

from pathlib import Path

from pico2d import load_image


ASSET_DIR = Path(__file__).resolve().parent / "assets"


class GameAssets:
    ATLAS_COLUMNS = 4
    ATLAS_ROWS = 2
    # Floor seam locations in each map background, measured from its top edge.
    BACKGROUND_GROUND_FROM_TOP = (
        (460, 560),
        (506, 512),
        (664, 645),
    )
    LIFT_DECK_TOP_FROM_IMAGE_TOP = 534
    LIFT_DECK_IMAGE_WIDTH_RATIO = 0.91
    GENERATOR_BOTTOM_PADDING = 24
    WATERWHEEL_BOTTOM_PADDING = 44
    CAMERA_BOTTOM_PADDING = 60
    # Visible bottom rows measured from the transparent source PNGs.
    GUARD_ROBOT_BOTTOM_RATIO = 961 / 1024
    GUARD_WRECKAGE_BOTTOM_RATIO = 871 / 979

    def __init__(self):
        self.title_screen = load_image(str(ASSET_DIR / "title_screen.png"))
        self.clear_screen = load_image(str(ASSET_DIR / "clear_screen.png"))
        self.detective_sheet = load_image(str(ASSET_DIR / "detective_spr.png"))
        self.past_background = load_image(str(ASSET_DIR / "past_lab.png"))
        self.present_background = load_image(str(ASSET_DIR / "present_lab.png"))
        self.map_backgrounds = (
            (self.past_background, self.present_background),
            (load_image(str(ASSET_DIR / "greenhouse_past.png")), load_image(str(ASSET_DIR / "greenhouse_present.png"))),
            (load_image(str(ASSET_DIR / "security_past.png")), load_image(str(ASSET_DIR / "security_present.png"))),
        )
        self.tiles = load_image(str(ASSET_DIR / "lab_tileset_clean.png"))
        self.seedling = load_image(str(ASSET_DIR / "seedling_device.png"))
        self.time_tree = load_image(str(ASSET_DIR / "time_tree.png"))
        self.guard_robot = load_image(str(ASSET_DIR / "guard_robot.png"))
        self.guard_robot_wreckage = load_image(str(ASSET_DIR / "guard_robot_wreckage.png"))
        self.evidence_clue = load_image(str(ASSET_DIR / "evidence_clue.png"))
        self.chrono_generator_on = load_image(str(ASSET_DIR / "chrono_generator_on.png"))
        self.chrono_generator_off = load_image(str(ASSET_DIR / "chrono_generator_off.png"))
        self.clockwork_lift_on = load_image(str(ASSET_DIR / "clockwork_lift_on.png"))
        self.clockwork_lift_off = load_image(str(ASSET_DIR / "clockwork_lift_off.png"))
        self.waterwheel_valve = load_image(str(ASSET_DIR / "waterwheel_valve.png"))
        self.waterwheel_valve_off = load_image(str(ASSET_DIR / "waterwheel_valve_off.png"))
        self.chronophoto_camera = load_image(str(ASSET_DIR / "chronophoto_camera.png"))
        self.chronophoto_camera_off = load_image(str(ASSET_DIR / "chronophoto_camera_off.png"))
        self.cell_width = self.tiles.w / self.ATLAS_COLUMNS
        self.cell_height = self.tiles.h // self.ATLAS_ROWS
        self.player_frames = {
            "idle": self._frame_rects(
                (
                    (133, 288, 346, 531),
                    (341, 505, 346, 534),
                    (561, 715, 350, 534),
                    (795, 952, 346, 534),
                    (1010, 1170, 346, 534),
                    (1238, 1401, 346, 535),
                )
            ),
            "walk": self._frame_rects(
                (
                    (130, 295, 584, 767),
                    (320, 475, 584, 767),
                    (490, 655, 584, 767),
                    (685, 835, 584, 767),
                    (875, 1030, 584, 767),
                    (1060, 1225, 584, 767),
                    (1260, 1420, 584, 767),
                )
            ),
            "jump": self._frame_rects(
                (
                    (125, 275, 801, 993),
                    (338, 488, 807, 977),
                    (505, 660, 801, 973),
                    (685, 851, 801, 978),
                    (858, 1036, 801, 992),
                    (1054, 1226, 811, 990),
                    (1260, 1430, 835, 996),
                )
            ),
        }

    def _frame_rects(self, visible_bounds):
        return [
            (left, self.detective_sheet.h - bottom, right - left, bottom - top)
            for left, right, top, bottom in visible_bounds
        ]

    def draw_player(self, animation, frame, x, y, height, facing_left):
        frames = self.player_frames[animation]
        left, bottom, source_width, source_height = frames[frame % len(frames)]
        width = height * source_width / source_height
        self.detective_sheet.clip_composite_draw(
            left,
            bottom,
            source_width,
            source_height,
            0,
            "h" if facing_left else "",
            x,
            y,
            width,
            height,
        )

    def draw_player_echo(self, animation, frame, x, y, height, facing_left, opacity):
        self.detective_sheet.opacify(opacity)
        try:
            self.draw_player(animation, frame, x, y, height, facing_left)
        finally:
            self.detective_sheet.opacify(1.0)

    def draw_time_tree(self, time_state, watered, x, y, grown_width=240):
        if time_state == "PRESENT" and watered:
            self.time_tree.draw(x, y, grown_width, 160)
        else:
            self.seedling.draw(x, y, 112, 112)

    def draw_guard_robot(self, time_state, x, y, facing_left=False):
        if time_state == "PAST":
            center_y = y + 96 * (self.GUARD_ROBOT_BOTTOM_RATIO - 0.5)
            self.guard_robot.clip_composite_draw(
                0,
                0,
                self.guard_robot.w,
                self.guard_robot.h,
                0,
                "h" if facing_left else "",
                x,
                center_y,
                96,
                96,
            )
        else:
            center_y = y + 80 * (self.GUARD_WRECKAGE_BOTTOM_RATIO - 0.5)
            self.guard_robot_wreckage.draw(x, center_y, 112, 80)

    def draw_evidence_clue(self, x, y):
        self.evidence_clue.draw(x, y, 56, 64)

    def draw_generator(self, x, surface_y, active, width=168):
        image = self.chrono_generator_on if active else self.chrono_generator_off
        scale = width / image.w
        height = image.h * scale
        bottom_padding = self.GENERATOR_BOTTOM_PADDING * scale
        image.draw(x, surface_y + height / 2 - bottom_padding, width, height)

    def clockwork_lift_layout(self, surface_y, deck_width):
        width = deck_width / self.LIFT_DECK_IMAGE_WIDTH_RATIO
        image = self.clockwork_lift_on
        scale = width / image.w
        height = image.h * scale
        deck_bottom_from_image_bottom = image.h - self.LIFT_DECK_TOP_FROM_IMAGE_TOP
        center_y = surface_y + (image.h / 2 - deck_bottom_from_image_bottom) * scale
        return width, height, center_y

    def draw_clockwork_lift(self, x, center_y, width, height, active):
        image = self.clockwork_lift_on if active else self.clockwork_lift_off
        image.draw(x, center_y, width, height)

    def draw_waterwheel(self, x, surface_y, active, width=176):
        image = self.waterwheel_valve if active else self.waterwheel_valve_off
        scale = width / image.w
        height = image.h * scale
        bottom_padding = self.WATERWHEEL_BOTTOM_PADDING * scale
        image.draw(x, surface_y + height / 2 - bottom_padding, width, height)

    def draw_chronophoto_camera(self, x, surface_y, active, width=84):
        image = self.chronophoto_camera if active else self.chronophoto_camera_off
        scale = width / image.w
        height = image.h * scale
        bottom_padding = self.CAMERA_BOTTOM_PADDING * scale
        image.draw(x, surface_y + height / 2 - bottom_padding, width, height)

    def draw_background(self, map_index, time_state, camera_x, camera_y, world_width, world_height, screen_width, screen_height, floor_y):
        time_index = 0 if time_state == "PAST" else 1
        image = self.map_backgrounds[map_index][time_index]
        crop_width = min(image.w, round(image.w * screen_width / world_width))
        crop_height = min(image.h, round(image.h * screen_height / world_height))
        source_left = round((image.w - crop_width) * camera_x / max(1, world_width - screen_width))
        ground_from_top = self.BACKGROUND_GROUND_FROM_TOP[map_index][time_index]
        ground_from_bottom = image.h - ground_from_top
        aligned_start = ground_from_bottom - crop_height * floor_y / screen_height
        aligned_end = image.h - crop_height
        vertical_progress = camera_y / max(1, world_height - screen_height)
        source_bottom = round(aligned_start + (aligned_end - aligned_start) * vertical_progress)
        source_left = max(0, min(image.w - crop_width, source_left))
        source_bottom = max(0, min(image.h - crop_height, source_bottom))
        image.clip_draw(
            source_left,
            source_bottom,
            crop_width,
            crop_height,
            screen_width / 2,
            screen_height / 2,
            screen_width,
            screen_height,
        )

    def draw_tile(self, column, row, center_x, center_y, width, height, source_width=None):
        left = column * self.cell_width
        left = round(left)
        bottom = 0 if row == self.ATLAS_ROWS - 1 else self.tiles.h - self.cell_height
        cell_right = round((column + 1) * self.cell_width)
        cell_width = cell_right - left
        self.tiles.clip_draw(
            left,
            bottom,
            cell_width if source_width is None else min(cell_width, round(source_width)),
            self.cell_height,
            center_x,
            center_y,
            width,
            height,
        )
