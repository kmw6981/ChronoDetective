"""Chrono Detective prototype entry point."""

import time

from pico2d import (
    SDL_KEYDOWN,
    SDL_KEYUP,
    SDL_QUIT,
    SDLK_a,
    SDLK_d,
    SDLK_e,
    SDLK_ESCAPE,
    SDLK_LEFT,
    SDLK_r,
    SDLK_RIGHT,
    SDLK_SPACE,
    SDLK_UP,
    SDLK_w,
    clear_canvas,
    close_canvas,
    draw_rectangle,
    draw_circle,
    draw_line,
    get_events,
    load_font,
    open_canvas,
    update_canvas,
)

from player import Player
from time_manager import TimeManager
from world import DemoWorld


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    font = load_font("C:/Windows/Fonts/arial.ttf", 18)
    player = Player()
    world = DemoWorld()
    clock = TimeManager()
    door_open = False
    complete = False
    transition_flash = 0.0
    message = "Find the control console in the past."
    message_time = 4.0
    running = True
    previous = time.perf_counter()

    while running:
        now = time.perf_counter()
        dt = min(now - previous, 1 / 30)
        previous = now
        clock.update(dt)
        message_time = max(0.0, message_time - dt)
        transition_flash = max(0.0, transition_flash - dt)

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
                    target = TimeManager.PAST if clock.state == TimeManager.PRESENT else TimeManager.PRESENT
                    if clock.switch(player, world.solids(target, door_open)):
                        transition_flash = 0.2
                        message = "Timeline shifted. Your position is unchanged."
                        message_time = 2.2
                    elif clock.last_switch_rejected:
                        message = "Blocked here. Step clear before shifting time."
                        message_time = 2.2
                    else:
                        message = "Chrono device recharging."
                        message_time = 1.2
                elif event.key in (SDLK_w, SDLK_UP) and pressed:
                    player.request_jump()
                elif event.key == SDLK_e and pressed:
                    if clock.state == TimeManager.PAST and abs(player.x - world.SWITCH_X) < 62:
                        door_open = True
                        message = "Past console activated. The present shutter is open!"
                        message_time = 3.5
                    else:
                        message = "The console only works in the past."
                        message_time = 2.0
                elif event.key == SDLK_r and pressed and complete:
                    player = Player()
                    clock = TimeManager()
                    door_open = False
                    complete = False
                    message = "Find the control console in the past."
                    message_time = 4.0

        solids = world.solids(clock.state, door_open)
        if not complete:
            player.update(dt, solids, (0, SCREEN_WIDTH))
            if player.x > world.EXIT_X and door_open:
                complete = True
                message = "CASE CLOSED  /  Demo complete  /  Press R to restart"
                message_time = 999.0
        clear_canvas()
        past = clock.state == TimeManager.PAST
        sky = (35, 69, 91) if past else (19, 27, 45)
        floor_color = (99, 130, 123) if past else (53, 72, 82)
        draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, *sky, filled=True)
        # Distant lab windows and broken silhouettes change with the timeline.
        for x in (92, 184, 640, 722):
            draw_rectangle(x, 236, x + 56, 344, 67 if past else 42, 112 if past else 61, 127 if past else 70, filled=True)
            draw_rectangle(x + 7, 245, x + 49, 336, 143 if past else 64, 189 if past else 87, 179 if past else 100, filled=True)
        draw_rectangle(0, 0, world.GAP_LEFT, world.FLOOR_Y, *floor_color, filled=True)
        draw_rectangle(world.GAP_RIGHT, 0, SCREEN_WIDTH, world.FLOOR_Y, *floor_color, filled=True)
        if past:
            draw_rectangle(world.GAP_LEFT, 0, world.GAP_RIGHT, world.FLOOR_Y, 135, 155, 133, filled=True)
            for x in range(world.GAP_LEFT + 16, world.GAP_RIGHT, 32):
                draw_line(x, 0, x - 12, 42, 87, 112, 103)
        # Past console; present version is dark and inactive.
        console_color = (93, 206, 168) if past else (87, 99, 104)
        draw_rectangle(world.SWITCH_X - 19, 42, world.SWITCH_X + 19, 124, *console_color, filled=True)
        draw_circle(world.SWITCH_X, 151, 18, 240, 198, 119, filled=True)
        draw_rectangle(world.SWITCH_X - 26, 126, world.SWITCH_X + 26, 137, 52, 69, 75, filled=True)
        if not door_open:
            draw_rectangle(*world.DOOR, 183, 94, 77, filled=True)
            for y in range(58, 210, 24):
                draw_line(800, y, 824, y, 226, 164, 105)
        else:
            draw_rectangle(800, 42, 824, 62, 82, 211, 165, filled=True)
        draw_rectangle(world.EXIT_X, 42, 952, 144, 59, 166, 161, filled=True)
        draw_rectangle(world.EXIT_X + 10, 54, 942, 132, 21, 38, 48, filled=True)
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
        font.draw(28, SCREEN_HEIGHT - 42, "CHRONO DETECTIVE", (229, 234, 238))
        font.draw(28, SCREEN_HEIGHT - 70, "A / D MOVE   W / UP JUMP   SPACE SHIFT TIME   E USE   ESC QUIT", (163, 177, 190))
        state_color = (151, 231, 191) if past else (194, 205, 214)
        font.draw(778, SCREEN_HEIGHT - 42, clock.state, state_color)
        draw_circle(927, 498, 18, *state_color, filled=False)
        draw_line(927, 498, 927, 498 + int(14 * (1 - clock.cooldown_ratio)), *state_color)
        if message_time > 0:
            font.draw(28, 24, message, (255, 216, 149) if not complete else (151, 231, 191))
        if transition_flash > 0:
            alpha = int(150 * transition_flash / 0.2)
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 255, 249, 220, alpha, True)
        update_canvas()

    close_canvas()


if __name__ == "__main__":
    main()
