"""Chrono Detective prototype entry point."""

from pico2d import close_canvas, open_canvas


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    close_canvas()


if __name__ == "__main__":
    main()
