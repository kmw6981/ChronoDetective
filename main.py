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
from audio_manager import AudioManager
from time_manager import TimeManager
from world import DemoWorld


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FALL_DEATH_Y = -120
DEATH_MESSAGE_SECONDS = 1.6


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    font = load_font("C:/Windows/Fonts/malgun.ttf", 18)
    assets = GameAssets()
    player = Player()
    world = DemoWorld()
    camera = Camera(SCREEN_WIDTH)
    clock = TimeManager()
    audio = AudioManager()
    audio.set_timeline(clock.state)
    complete = False
    death_timer = 0.0
    transition_flash = 0.0
    echo_timer = 0.0
    echo_duration = 0.22
    echo_pose = None
    current_stage = world.stage_index_at(player.x)
    message = "과거로 이동해 첫 콘솔을 조사하세요."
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
        echo_timer = max(0.0, echo_timer - dt)
        if echo_timer == 0:
            echo_pose = None
        if death_timer > 0:
            death_timer = max(0.0, death_timer - dt)
            if death_timer == 0:
                player = Player()
                clock = TimeManager()
                audio.set_timeline(clock.state)
                current_stage = world.stage_index_at(player.x)
                camera.follow(player.x, world.WIDTH)
                message = "입구에서 다시 시작합니다. 다른 경로를 찾아보세요."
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
                    animation, frame = player.animation_frame()
                    previous_pose = (animation, frame, player.x, player.y + 5, player.facing_left)
                    if clock.switch(
                        player,
                        world.solids(target),
                        bounds=(0, world.WIDTH),
                    ):
                        transition_flash = 0.2
                        echo_pose = previous_pose
                        echo_timer = echo_duration
                        audio.play_time_shift()
                        audio.set_timeline(clock.state)
                        message = (
                            "끼임을 피해 가장 가까운 안전 위치로 이동했습니다."
                            if clock.last_switch_corrected
                            else "시간이 바뀌었습니다. 현재 위치를 유지합니다."
                        )
                        message_time = 2.5
                    elif clock.last_switch_rejected:
                        audio.play_blocked()
                        message = "이 위치에서는 시간 이동을 할 수 없습니다."
                        message_time = 2.2
                    else:
                        message = "회중시계 충전 중입니다."
                        message_time = 1.2
                elif event.key in (SDLK_w, SDLK_UP) and pressed:
                    player.request_jump()
                elif event.key == SDLK_e and pressed:
                    _, message = world.interact(player, clock.state)
                    message_time = 3.0
                elif event.key == SDLK_r and pressed and complete:
                    player = Player()
                    clock = TimeManager()
                    audio.set_timeline(clock.state)
                    world.reset()
                    current_stage = world.stage_index_at(player.x)
                    complete = False
                    message = "과거로 이동해 첫 콘솔을 조사하세요."
                    message_time = 4.0

        world.update(dt)
        solids = world.solids(clock.state)
        if not complete and death_timer == 0:
            player.update(dt, solids, (0, world.WIDTH))
            camera.follow(player.x, world.WIDTH)
            player_stage = world.stage_index_at(player.x)
            if player_stage != current_stage:
                current_stage = player_stage
                stage_name = world.STAGES[current_stage][2]
                message = f"구역 {current_stage + 1}: {stage_name}"
                message_time = 2.8
            if player.y < FALL_DEATH_Y or world.robot_hits(player, clock.state):
                death_timer = DEATH_MESSAGE_SECONDS
                message = "사망했습니다"
                message_time = DEATH_MESSAGE_SECONDS
            elif player.x > world.EXIT_X and len(world.open_doors) == len(world.shutters):
                complete = True
                message = "사건 해결! R 키를 눌러 다시 시작하세요."
                message_time = 999.0
        clear_canvas()
        past = clock.state == TimeManager.PAST
        assets.draw_background(
            clock.state,
            camera.x,
            world.WIDTH,
            SCREEN_WIDTH,
            SCREEN_HEIGHT,
        )
        floor_row = 0 if past else 1
        for world_x, width in world.tile_map.visible_floor_tiles(camera.x, SCREEN_WIDTH):
            assets.draw_tile(
                0,
                floor_row,
                camera.screen_x(world_x + width / 2),
                40,
                width,
                80,
                assets.cell_width * width / world.tile_map.TILE_WIDTH,
            )

        if past:
            for bridge in world.bridges:
                left, _, right, _ = bridge.bounds
                if not camera.is_visible(bridge.x, right - left, SCREEN_WIDTH, padding=8):
                    continue
                assets.draw_tile(
                    1,
                    0,
                    camera.screen_x((left + right) / 2),
                    33,
                    right - left,
                    90,
                )

        if camera.is_visible(world.time_tree.x, 240, SCREEN_WIDTH, padding=8):
            assets.draw_time_tree(
                clock.state,
                world.time_tree.watered,
                camera.screen_x(world.time_tree.x),
                world.FLOOR_Y + 80,
            )
        guard_x = world.guard_robot.x if past else world.guard_robot.start_x
        if camera.is_visible(guard_x, 112, SCREEN_WIDTH, padding=8):
            assets.draw_guard_robot(
                clock.state,
                camera.screen_x(guard_x),
                world.FLOOR_Y,
            )

        for index, console in enumerate(world.consoles):
            if not camera.is_visible(console.x, 132, SCREEN_WIDTH, padding=8):
                continue
            console_powered = clock.state == console.required_state or index in world.open_doors
            assets.draw_tile(
                2,
                0 if console_powered else 1,
                camera.screen_x(console.x),
                99,
                132,
                126,
            )

        for index, shutter in enumerate(world.shutters):
            x1, _, x2, _ = shutter.bounds
            if not camera.is_visible((x1 + x2) / 2, 150, SCREEN_WIDTH, padding=8):
                continue
            assets.draw_tile(
                3,
                1 if shutter.opened else 0,
                camera.screen_x((x1 + x2) / 2),
                133,
                150,
                240,
            )

        if camera.is_visible(world.EXIT_X + 24, 150, SCREEN_WIDTH, padding=8):
            assets.draw_tile(
                3,
                1,
                camera.screen_x(world.EXIT_X + 24),
                133,
                150,
                240,
            )
        for clue in world.clues:
            if not clue.collected and camera.is_visible(clue.x, 56, SCREEN_WIDTH, padding=8):
                assets.draw_evidence_clue(
                    camera.screen_x(clue.x),
                    world.FLOOR_Y + 28,
                )
        animation, frame = player.animation_frame()
        if echo_pose is not None and echo_timer > 0:
            echo_animation, echo_frame, echo_x, echo_y, echo_facing_left = echo_pose
            assets.draw_player_echo(
                echo_animation,
                echo_frame,
                camera.screen_x(echo_x),
                echo_y,
                64,
                echo_facing_left,
                0.38 * echo_timer / echo_duration,
            )
        assets.draw_player(
            animation,
            frame,
            camera.screen_x(player.x),
            player.y + 5,
            64,
            player.facing_left,
        )
        font.draw(28, SCREEN_HEIGHT - 42, "크로노 디텍티브", (229, 234, 238))
        font.draw(28, SCREEN_HEIGHT - 70, "A/D 이동   W/↑ 점프   SPACE 시간 이동   E 조사   R 다시 시작   ESC 종료", (163, 177, 190))
        stage_index = world.stage_index_at(player.x)
        _, _, stage_name, stage_objective = world.STAGES[stage_index]
        stage_color = (229, 205, 158) if past else (190, 211, 223)
        font.draw(
            28,
            SCREEN_HEIGHT - 104,
            f"구역 {stage_index + 1} / {len(world.STAGES)}   {stage_name}",
            stage_color,
        )
        if stage_index in world.open_doors:
            objective = "콘솔과 증거를 확보했습니다. 다음 구역으로 이동하세요."
        elif stage_index == 1:
            if not world.time_tree.watered:
                objective = (
                    "과거에서 묘목에 물을 주세요."
                    if world.clues[stage_index].collected
                    else "과거에서 묘목에 물을 주고 이 구역의 증거를 확보하세요."
                )
            elif not world.clues[stage_index].collected:
                objective = "증거가 남아 있습니다. 기록물 근처에서 E를 누르세요."
            else:
                objective = "과거에서 연결된 콘솔을 작동하세요."
        elif not world.clues[stage_index].collected:
            objective = f"콘솔을 작동하고 {stage_index + 1}구역의 증거를 확보하세요."
        else:
            objective = stage_objective
        font.draw(28, SCREEN_HEIGHT - 128, objective, (180, 193, 202))
        state_color = (151, 231, 191) if past else (194, 205, 214)
        time_label = "과거" if past else "현재"
        font.draw(778, SCREEN_HEIGHT - 42, time_label, state_color)
        chrono_status = "전환 가능" if clock.cooldown == 0 else f"충전 중 {clock.cooldown:.1f}초"
        font.draw(778, SCREEN_HEIGHT - 70, chrono_status, state_color)
        collected_clues = sum(clue.collected for clue in world.clues)
        font.draw(778, SCREEN_HEIGHT - 104, f"단서 {collected_clues} / {len(world.clues)}", (229, 205, 158))
        draw_circle(927, 498, 18, *state_color, filled=False)
        draw_line(927, 498, 927, 498 + int(14 * (1 - clock.cooldown_ratio)), *state_color)
        if message_time > 0:
            font.draw(28, 24, message, (255, 216, 149) if not complete else (151, 231, 191))
        if transition_flash > 0:
            alpha = int(150 * transition_flash / 0.2)
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 255, 249, 220, alpha, True)
        if death_timer > 0:
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 12, 22, 205, True)
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 18, "사망했습니다", (255, 126, 132))
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 18, "입구로 되돌아갑니다...", (230, 220, 197))
        update_canvas()

    audio.stop()
    close_canvas()


if __name__ == "__main__":
    main()
