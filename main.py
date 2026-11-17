"""Chrono Detective prototype entry point."""

import time

from pico2d import (
    SDL_KEYDOWN,
    SDL_KEYUP,
    SDL_QUIT,
    SDLK_a,
    SDLK_d,
    SDLK_ESCAPE,
    SDLK_LEFT,
    SDLK_RIGHT,
    SDLK_SPACE,
    clear_canvas,
    close_canvas,
    draw_rectangle,
    get_events,
    load_font,
    open_canvas,
    update_canvas,
)

from player import Player


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    font = load_font("C:/Windows/Fonts/arial.ttf", 18)
    player = Player()
    running = True
    previous = time.perf_counter()

    while running:
        now = time.perf_counter()
        dt = min(now - previous, 1 / 30)
        previous = now

        for event in get_events():
            if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
                running = False
            elif event.type in (SDL_KEYDOWN, SDL_KEYUP):
                pressed = event.type == SDL_KEYDOWN
                if event.key in (SDLK_a, SDLK_LEFT):
                    player.left = pressed
                elif event.key in (SDLK_d, SDLK_RIGHT):
                    player.right = pressed
                elif event.key == SDLK_SPACE and pressed:
                    player.request_jump()

        player.update(dt, [(0, 0, SCREEN_WIDTH, 42)], (0, SCREEN_WIDTH))

        clear_canvas()
        draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 19, 27, 45, filled=True)
        draw_rectangle(0, 0, SCREEN_WIDTH, 42, 53, 72, 82, filled=True)
        draw_rectangle(
            player.x - player.WIDTH / 2,
            player.y - player.HEIGHT / 2,
            player.x + player.WIDTH / 2,
            player.y + player.HEIGHT / 2,
            236,
            185,
            104,
            filled=True,
        )
        font.draw(28, SCREEN_HEIGHT - 42, "CHRONO DETECTIVE  /  MOVEMENT PROTOTYPE", (229, 234, 238))
        font.draw(28, SCREEN_HEIGHT - 70, "A / D or arrows to move   SPACE to jump   ESC to quit", (163, 177, 190))
        update_canvas()

    close_canvas()


if __name__ == "__main__":
    main()
