"""Bitmap assets used by the scrolling demo stage."""

from pathlib import Path

from pico2d import load_image


ASSET_DIR = Path(__file__).resolve().parent / "assets"


class GameAssets:
    ATLAS_COLUMNS = 4
    ATLAS_ROWS = 2

    def __init__(self):
        self.detective_sheet = load_image(str(ASSET_DIR / "detective_spr.png"))
        self.past_background = load_image(str(ASSET_DIR / "past_lab.png"))
        self.present_background = load_image(str(ASSET_DIR / "present_lab.png"))
        self.tiles = load_image(str(ASSET_DIR / "lab_tileset_clean.png"))
        self.cell_width = self.tiles.w / self.ATLAS_COLUMNS
        self.cell_height = self.tiles.h // self.ATLAS_ROWS
        self.player_frames = {
            "idle": self._make_frames(
                ((120, 300), (325, 505), (545, 715), (780, 955), (995, 1170), (1225, 1405)),
                346,
                539,
            ),
            "walk": self._make_frames(
                ((130, 295), (320, 475), (490, 655), (685, 835), (875, 1030), (1060, 1225), (1260, 1420)),
                584,
                767,
            ),
            "jump": self._make_frames(
                ((125, 275), (338, 492), (500, 660), (685, 852), (855, 1036), (1054, 1226), (1260, 1430)),
                801,
                1024,
            ),
        }

    def _make_frames(self, horizontal_cells, visual_top, visual_bottom):
        source_bottom = self.detective_sheet.h - visual_bottom
        source_height = visual_bottom - visual_top
        return [
            (left, source_bottom, right - left, source_height)
            for left, right in horizontal_cells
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

    def draw_background(self, time_state, center_x, world_width, screen_height):
        image = self.past_background if time_state == "PAST" else self.present_background
        crop_height = round(image.w * screen_height / world_width)
        crop_bottom = image.h - crop_height
        image.clip_draw(
            0,
            crop_bottom,
            image.w,
            crop_height,
            center_x,
            screen_height / 2,
            world_width,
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
