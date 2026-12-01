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
from camera import Camera
from game_assets import GameAssets
from time_manager import TimeManager
from world import DemoWorld


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FALL_DEATH_Y = -120
DEATH_MESSAGE_SECONDS = 1.6


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    font = load_font("C:/Windows/Fonts/arial.ttf", 18)
    assets = GameAssets()
    player = Player()
    world = DemoWorld()
    camera = Camera(SCREEN_WIDTH)
    clock = TimeManager()
    open_doors = set()
    complete = False
    death_timer = 0.0
    transition_flash = 0.0
    current_stage = world.stage_index_at(player.x)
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
        if death_timer > 0:
            death_timer = max(0.0, death_timer - dt)
            if death_timer == 0:
                player = Player()
                clock = TimeManager()
                current_stage = world.stage_index_at(player.x)
                camera.follow(player.x, world.WIDTH)
                message = "Rewound to the entrance. Try another route."
                message_time = 2.5

        for event in get_events():
            if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
                running = False
            elif death_timer > 0:
                continue
            elif event.type in (SDL_KEYDOWN, SDL_KEYUP):
                pressed = event.type == SDL_KEYDOWN
                if event.key in (SDLK_a, SDLK_LEFT):
                    player.left = pressed
                elif event.key in (SDLK_d, SDLK_RIGHT):
                    player.right = pressed
                elif event.key == SDLK_SPACE and pressed:
                    target = TimeManager.PAST if clock.state == TimeManager.PRESENT else TimeManager.PRESENT
                    if clock.switch(player, world.solids(target, open_doors)):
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
                    nearby_switch = next(
                        (index for index, x in enumerate(world.SWITCHES) if abs(player.x - x) < 62),
                        None,
                    )
                    if nearby_switch is not None and clock.state == world.CONSOLE_STATES[nearby_switch]:
                        open_doors.add(nearby_switch)
                        state_name = "Past" if clock.state == TimeManager.PAST else "Present"
                        message = f"{state_name} console {nearby_switch + 1} activated. A shutter is open!"
                        message_time = 3.5
                    elif nearby_switch is not None:
                        required = world.CONSOLE_STATES[nearby_switch].title()
                        message = f"This console only works in the {required.lower()}."
                        message_time = 2.0
                    else:
                        message = "No console nearby."
                        message_time = 1.5
                elif event.key == SDLK_r and pressed and complete:
                    player = Player()
                    clock = TimeManager()
                    open_doors.clear()
                    current_stage = world.stage_index_at(player.x)
                    complete = False
                    message = "Find the control console in the past."
                    message_time = 4.0

        solids = world.solids(clock.state, open_doors)
        if not complete and death_timer == 0:
            player.update(dt, solids, (0, world.WIDTH))
            camera.follow(player.x, world.WIDTH)
            player_stage = world.stage_index_at(player.x)
            if player_stage != current_stage:
                current_stage = player_stage
                stage_name = world.STAGES[current_stage][2]
                message = f"Stage {current_stage + 1}: {stage_name}"
                message_time = 2.8
            if player.y < FALL_DEATH_Y:
                death_timer = DEATH_MESSAGE_SECONDS
                message = "YOU DIED"
                message_time = DEATH_MESSAGE_SECONDS
            elif player.x > world.EXIT_X and len(open_doors) == len(world.DOORS):
                complete = True
                message = "CASE CLOSED  /  Demo complete  /  Press R to restart"
                message_time = 999.0
        clear_canvas()
        past = clock.state == TimeManager.PAST
        assets.draw_background(
            clock.state,
            camera.screen_x(world.WIDTH / 2),
            world.WIDTH,
            SCREEN_HEIGHT,
        )
        floor_row = 0 if past else 1
        for x1, _, x2, _ in world.floor_segments:
            world_x = x1
            while world_x < x2:
                width = min(220, x2 - world_x)
                assets.draw_tile(
                    0,
                    floor_row,
                    camera.screen_x(world_x + width / 2),
                    40,
                    width,
                    80,
                    assets.cell_width * width / 220,
                )
                world_x += width

        if past:
            for left, right in world.GAPS:
                assets.draw_tile(
                    1,
                    0,
                    camera.screen_x((left + right) / 2),
                    33,
                    right - left,
                    90,
                )

        for index, switch_x in enumerate(world.SWITCHES):
            console_powered = clock.state == world.CONSOLE_STATES[index] or index in open_doors
            assets.draw_tile(
                2,
                0 if console_powered else 1,
                camera.screen_x(switch_x),
                99,
                132,
                126,
            )

        for index, (x1, _, x2, _) in enumerate(world.DOORS):
            assets.draw_tile(
                3,
                1 if index in open_doors else 0,
                camera.screen_x((x1 + x2) / 2),
                133,
                150,
                240,
            )

        assets.draw_tile(
            3,
            1,
            camera.screen_x(world.EXIT_X + 24),
            133,
            150,
            240,
        )
        animation, frame = player.animation_frame()
        assets.draw_player(
            animation,
            frame,
            camera.screen_x(player.x),
            player.y + 5,
            64,
            player.facing_left,
        )
        font.draw(28, SCREEN_HEIGHT - 42, "CHRONO DETECTIVE", (229, 234, 238))
        font.draw(28, SCREEN_HEIGHT - 70, "A / D MOVE   W / UP JUMP   SPACE SHIFT TIME   E USE   ESC QUIT", (163, 177, 190))
        stage_index = world.stage_index_at(player.x)
        _, _, stage_name, stage_objective = world.STAGES[stage_index]
        stage_color = (229, 205, 158) if past else (190, 211, 223)
        font.draw(
            28,
            SCREEN_HEIGHT - 104,
            f"STAGE {stage_index + 1} / {len(world.STAGES)}   {stage_name}",
            stage_color,
        )
        objective = (
            "Console online. Continue through the shutter."
            if stage_index in open_doors
            else stage_objective
        )
        font.draw(28, SCREEN_HEIGHT - 128, objective, (180, 193, 202))
        state_color = (151, 231, 191) if past else (194, 205, 214)
        font.draw(778, SCREEN_HEIGHT - 42, clock.state, state_color)
        chrono_status = "READY" if clock.cooldown == 0 else f"RECHARGING {clock.cooldown:.1f}s"
        font.draw(778, SCREEN_HEIGHT - 70, chrono_status, state_color)
        draw_circle(927, 498, 18, *state_color, filled=False)
        draw_line(927, 498, 927, 498 + int(14 * (1 - clock.cooldown_ratio)), *state_color)
        if message_time > 0:
            font.draw(28, 24, message, (255, 216, 149) if not complete else (151, 231, 191))
        if transition_flash > 0:
            alpha = int(150 * transition_flash / 0.2)
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 255, 249, 220, alpha, True)
        if death_timer > 0:
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 12, 22, 205, True)
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 18, "YOU DIED", (255, 126, 132))
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 18, "Rewinding to the entrance...", (230, 220, 197))
        update_canvas()

    close_canvas()


if __name__ == "__main__":
    main()
