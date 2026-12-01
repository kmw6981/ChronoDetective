"""Chrono Detective: three large maps with Korean UI and vertical scrolling."""

import time

from pico2d import (
    SDL_KEYDOWN, SDL_KEYUP, SDL_QUIT, SDLK_a, SDLK_d, SDLK_e, SDLK_ESCAPE,
    SDLK_LEFT, SDLK_r, SDLK_RIGHT, SDLK_SPACE, SDLK_UP, SDLK_w,
    clear_canvas, close_canvas, draw_circle, draw_line, draw_rectangle,
    get_events, load_font, open_canvas, update_canvas,
)

from audio_manager import AudioManager
from camera import Camera
from game_assets import GameAssets
from player import Player
from time_manager import TimeManager
from world import DemoWorld


SCREEN_WIDTH = 960
SCREEN_HEIGHT = 540
FALL_DEATH_Y = -120
DEATH_MESSAGE_SECONDS = 1.6


def draw_world_badge(font, center_x, center_y, label, enabled, accent):
    text_color = accent if enabled else (145, 158, 169)
    width = max(124, len(label) * 18 + 30)
    left = center_x - width / 2
    right = center_x + width / 2
    draw_rectangle(left, center_y - 14, right, center_y + 14, 8, 18, 29, 232, True)
    draw_line(left + 4, center_y + 13, right - 4, center_y + 13, *accent)
    draw_circle(left + 12, center_y, 4, *text_color, filled=True)
    font.draw(left + 24, center_y - 6, label, text_color)


def main():
    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    font = load_font("C:/Windows/Fonts/malgun.ttf", 18)
    assets = GameAssets()
    world = DemoWorld()
    player = Player(*world.spawn)
    camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
    camera.follow(player.x, player.y, world.WIDTH, world.HEIGHT)
    clock = TimeManager()
    audio = AudioManager()
    audio.set_timeline(clock.state)
    complete = False
    death_timer = transition_flash = echo_timer = 0.0
    echo_duration = 0.22
    echo_pose = None
    message = "과거로 이동해 콘솔과 증거를 조사하세요."
    message_time = 4.0
    running = True
    previous = time.perf_counter()

    while running:
        now = time.perf_counter()
        dt = min(now - previous, 1 / 30)
        previous = now
        clock.update(dt)
        audio.update(dt)
        message_time = max(0.0, message_time - dt)
        transition_flash = max(0.0, transition_flash - dt)
        echo_timer = max(0.0, echo_timer - dt)
        if echo_timer == 0:
            echo_pose = None
        if death_timer > 0:
            death_timer = max(0.0, death_timer - dt)
            if death_timer == 0:
                player = Player(*world.spawn)
                clock = TimeManager()
                audio.set_timeline(clock.state)
                camera.follow(player.x, player.y, world.WIDTH, world.HEIGHT)
                message = "현재 맵 입구에서 다시 시작합니다."
                message_time = 2.5

        for event in get_events():
            if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
                running = False
            elif event.type == SDL_KEYDOWN and event.key == SDLK_r:
                if complete:
                    world.reset()
                    message = "첫 번째 맵부터 다시 시작합니다."
                else:
                    world.restart_current()
                    message = "현재 맵을 입구부터 다시 시작합니다."
                player = Player(*world.spawn)
                clock = TimeManager()
                audio.set_timeline(clock.state)
                camera.follow(player.x, player.y, world.WIDTH, world.HEIGHT)
                complete = False
                death_timer = 0.0
                echo_pose = None
                echo_timer = 0.0
                message_time = 3.0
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
                    if clock.switch(player, world.solids(target), bounds=(0, world.WIDTH)):
                        transition_flash = 0.2
                        echo_pose, echo_timer = previous_pose, echo_duration
                        audio.play_time_shift()
                        audio.set_timeline(clock.state)
                        message = "시간이 바뀌었습니다. 현재 위치를 확인하세요."
                        message_time = 2.2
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

        world.update(dt, player, clock.state)
        if not complete and death_timer == 0:
            player.update(dt, world.solids(clock.state), (0, world.WIDTH))
            camera.follow(player.x, player.y, world.WIDTH, world.HEIGHT, dt)
            if (
                world.TREE_BRIDGE_END_X is not None
                and world.time_tree.watered
                and clock.state == "PRESENT"
                and player.x >= world.TREE_BRIDGE_END_X
            ):
                world.tree_bridge_crossed = True
            if world.robot_hits(player, clock.state) or player.y < FALL_DEATH_Y:
                death_timer = DEATH_MESSAGE_SECONDS
                message = "사망했습니다"
                message_time = DEATH_MESSAGE_SECONDS
            elif (
                player.x >= world.EXIT_X and 0 in world.open_doors
                and abs(player.y - player.HEIGHT / 2 - world.EXIT_Y) <= 36
            ):
                if world.next_map():
                    player = Player(*world.spawn)
                    camera.follow(player.x, player.y, world.WIDTH, world.HEIGHT)
                    message = f"{world.MAPS[world.map_index]['name']}에 도착했습니다."
                    message_time = 3.0
                else:
                    complete = True
                    message = "모든 사건을 해결했습니다! R 키로 다시 시작하세요."
                    message_time = 999.0

        clear_canvas()
        assets.draw_background(
            world.map_index, clock.state, camera.x, camera.y,
            world.WIDTH, world.HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
        )
        floor_row = 0 if clock.state == TimeManager.PAST else 1
        platform_surface_offset = 3
        for x, bottom, width, top in world.tile_map.visible_platform_tiles(
            camera.x, camera.y, SCREEN_WIDTH, SCREEN_HEIGHT, clock.state,
        ):
            # Both timeline variants share one surface baseline to prevent a
            # visible floor hop when switching between past and present.
            assets.draw_tile(
                0, floor_row, camera.screen_x(x + width / 2), camera.screen_y(top - platform_surface_offset),
                width, 80, assets.cell_width * width / world.tile_map.TILE_WIDTH,
            )

        if clock.state == TimeManager.PAST:
            for bridge in world.bridges:
                left, bottom, right, top = bridge.bounds
                if camera.is_visible(bridge.x, (bottom + top) / 2, right - left, top - bottom, 8):
                    assets.draw_tile(1, 0, camera.screen_x(bridge.x), camera.screen_y(world.FLOOR_Y - 13), right - left, 90)

        tree = world.time_tree
        tree_surface = world.tile_map.surface_height_at(tree.x)
        tree_grown = clock.state == "PRESENT" and tree.watered
        tree_draw_x = tree.platform_center_x if tree_grown else tree.x
        tree_draw_width = tree.platform_width if tree_grown else 112
        tree_draw_height = 160 if tree_grown else 112
        tree_draw_y = tree_surface + tree_draw_height / 2
        if tree.x > -1000 and camera.is_visible(tree_draw_x, tree_draw_y, tree_draw_width, tree_draw_height, 8):
            assets.draw_time_tree(
                clock.state, tree.watered, camera.screen_x(tree_draw_x),
                camera.screen_y(tree_draw_y), tree.platform_width,
            )
        if world.generator.x > -1000:
            generator_surface = world.tile_map.surface_height_at(world.generator.x)
            generator_draw_y = generator_surface + 54
            if camera.is_visible(world.generator.x, generator_draw_y, 180, 120, 8):
                assets.draw_generator(camera.screen_x(world.generator.x), camera.screen_y(generator_surface))
                if world.generator.powered:
                    label = "과거 수리 완료" if clock.state == TimeManager.PAST else "현재 승강기 연결"
                    active = True
                    accent = (151, 231, 191) if clock.state == TimeManager.PAST else (94, 231, 222)
                elif clock.state == TimeManager.PAST:
                    label, active, accent = "과거 · E 수리", True, (247, 195, 103)
                else:
                    label, active, accent = "과거에서 수리", False, (247, 195, 103)
                draw_world_badge(
                    font, camera.screen_x(world.generator.x), camera.screen_y(generator_surface + 132),
                    label, active, accent,
                )
        if world.waterwheel.x > -1000:
            wheel_surface = world.tile_map.surface_height_at(world.waterwheel.x)
            wheel_draw_y = wheel_surface + 54
            if camera.is_visible(world.waterwheel.x, wheel_draw_y, 190, 128, 8):
                assets.draw_waterwheel(camera.screen_x(world.waterwheel.x), camera.screen_y(wheel_surface))
                wheel_ready = clock.state == TimeManager.PAST and not world.waterwheel.opened
                wheel_label = "과거 · E 밸브" if wheel_ready else "과거에서 밸브 조작"
                if world.waterwheel.opened:
                    wheel_label = "급수 밸브 열림"
                draw_world_badge(
                    font, camera.screen_x(world.waterwheel.x), camera.screen_y(wheel_surface + 142),
                    wheel_label, wheel_ready or world.waterwheel.opened, (111, 221, 195),
                )
        if world.clockwork_lift is not None:
            lift = world.clockwork_lift
            lift_width, lift_height, lift_draw_y = assets.clockwork_lift_layout(lift.y, lift.width)
            if camera.is_visible(lift.x, lift_draw_y, lift_width, lift_height, 8):
                assets.draw_clockwork_lift(
                    camera.screen_x(lift.x), camera.screen_y(lift_draw_y), lift_width, lift_height,
                )
                lift_active = world.generator.powered and clock.state == TimeManager.PRESENT
                if not world.generator.powered:
                    lift_label = "과거에서 발전기 수리" if clock.state == TimeManager.PRESENT else "발전기 복구 후 이용"
                    lift_color = (155, 165, 173)
                elif clock.state == TimeManager.PRESENT:
                    lift_label, lift_color = "현재 · 탑승 가능", (94, 231, 222)
                else:
                    lift_label, lift_color = "현재에서 탑승", (247, 195, 103)
                if lift_active:
                    draw_line(
                        camera.screen_x(lift.x - lift.width / 2), camera.screen_y(lift.y + 3),
                        camera.screen_x(lift.x + lift.width / 2), camera.screen_y(lift.y + 3),
                        *lift_color,
                    )
                lift_badge_y = camera.screen_y(lift.y + lift_height / 2 + 26)
                draw_world_badge(font, camera.screen_x(lift.x), lift_badge_y, lift_label, lift_active, lift_color)
        if world.map_index == 2:
            robot_x = world.guard_robot.x if clock.state == "PAST" else world.guard_robot.start_x
            robot_route_y = world.guard_robot.route_y
            if camera.is_visible(robot_x, robot_route_y + 38, 112, 96, 8):
                assets.draw_guard_robot(clock.state, camera.screen_x(robot_x), camera.screen_y(robot_route_y))

        for index, console in enumerate(world.consoles):
            console_surface = world.tile_map.surface_height_at(console.x)
            powered = clock.state == console.required_state or index in world.open_doors
            console_row = 0 if powered else 1
            # The two era variants have different transparent padding below them.
            base_offset = 40 if console_row == 0 else 63
            console_draw_y = console_surface + base_offset
            if camera.is_visible(console.x, console_draw_y, 132, 126, 8):
                assets.draw_tile(2, console_row, camera.screen_x(console.x), camera.screen_y(console_draw_y), 132, 126)
        for shutter in world.shutters:
            x1, y1, x2, y2 = shutter.bounds
            if camera.is_visible((x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1, 8):
                door_row = 1 if shutter.opened else 0
                door_center_y = (y1 + y2) / 2 - (36 if door_row == 0 else 0)
                assets.draw_tile(3, door_row, camera.screen_x((x1 + x2) / 2), camera.screen_y(door_center_y), x2 - x1, y2 - y1)
        if camera.is_visible(world.EXIT_X, world.EXIT_Y + 120, 100, 240, 8):
            assets.draw_tile(3, 1, camera.screen_x(world.EXIT_X), camera.screen_y(world.EXIT_Y + 120), 100, 240)
        for clue in world.clues:
            clue_surface = world.tile_map.surface_height_at(clue.x)
            if not clue.collected and camera.is_visible(clue.x, clue_surface + 28, 96, 72, 8):
                if world.map_index == 2 and clue.required_state == "PRESENT":
                    assets.draw_chronophoto_camera(camera.screen_x(clue.x), camera.screen_y(clue_surface))
                else:
                    assets.draw_evidence_clue(camera.screen_x(clue.x), camera.screen_y(clue.y))

        animation, frame = player.animation_frame()
        if echo_pose is not None and echo_timer > 0:
            anim, echo_frame, x, y, facing_left = echo_pose
            assets.draw_player_echo(anim, echo_frame, camera.screen_x(x), camera.screen_y(y), 64, facing_left, 0.38 * echo_timer / echo_duration)
        assets.draw_player(animation, frame, camera.screen_x(player.x), camera.screen_y(player.y + 5), 64, player.facing_left)

        map_name = world.MAPS[world.map_index]["name"]
        objective = world.MAPS[world.map_index]["objective"]
        if world.map_index == 0 and world.generator.x > -1000:
            if not world.generator.powered:
                objective = "과거에서 시간 발전기를 복구하세요."
            elif not world.lift_used:
                objective = "현재로 전환해 움직이는 승강기를 타고 위층에 오르세요."
            elif not world.clues[0].collected:
                objective = "기록 보관층에서 단서를 찾아 조사하세요."
            elif not world.consoles[0].activated:
                objective = "과거에서 보안 콘솔을 작동하세요."
        if world.map_index == 1:
            if world.waterwheel.x > -1000 and not world.waterwheel.opened:
                objective = "과거에서 수차 밸브를 열어 급수로를 연결하세요."
            elif not world.time_tree.watered:
                objective = "과거에서 묘목에 물을 주세요. 나무가 다음 발판까지 자랍니다."
            elif not world.tree_bridge_crossed:
                objective = "현재로 이동해 자란 나무 다리를 건너세요."
            elif not world.clues[0].collected:
                objective = "온실 기록물을 찾아 조사하세요."
            else:
                objective = "과거에서 온실 콘솔을 작동하세요."
        if world.map_index == 2 and world.generator.x > -1000:
            if not world.generator.powered:
                objective = "과거에서 발전기를 복구하세요."
            elif not world.lift_used:
                objective = "현재 승강기를 타고 순찰 기록에 접근하세요."
            elif not world.clues[0].collected:
                objective = "현재에서 시간 사진을 촬영하세요."
            elif not world.hidden_path_crossed:
                objective = "과거로 전환해 사진 속 숨은 길을 건너세요."
            elif not world.consoles[0].activated:
                objective = "현재 콘솔을 작동해 보안 셔터를 여세요."
        if 0 in world.open_doors:
            objective = "셔터가 열렸습니다. 오른쪽 출구로 이동하세요."
        draw_rectangle(12, SCREEN_HEIGHT - 148, SCREEN_WIDTH - 12, SCREEN_HEIGHT - 12, 8, 18, 29, 168, True)
        draw_line(12, SCREEN_HEIGHT - 148, SCREEN_WIDTH - 12, SCREEN_HEIGHT - 148, 75, 111, 123)
        font.draw(28, SCREEN_HEIGHT - 38, "크로노 디텍티브", (229, 234, 238))
        font.draw(28, SCREEN_HEIGHT - 66, "A/D 이동   W/↑ 점프   SPACE 시간 이동   E 조사   R 맵 재시작   ESC 종료", (163, 177, 190))
        font.draw(28, SCREEN_HEIGHT - 98, f"맵 {world.map_index + 1} / 3   {map_name}", (229, 205, 158))
        font.draw(28, SCREEN_HEIGHT - 122, objective, (180, 193, 202))
        past = clock.state == TimeManager.PAST
        state_color = (151, 231, 191) if past else (194, 205, 214)
        font.draw(778, SCREEN_HEIGHT - 38, "과거" if past else "현재", state_color)
        status = "전환 가능" if clock.cooldown == 0 else f"충전 중 {clock.cooldown:.1f}초"
        font.draw(778, SCREEN_HEIGHT - 66, status, state_color)
        font.draw(778, SCREEN_HEIGHT - 98, f"단서 {int(world.clues[0].collected)} / 1", (229, 205, 158))
        draw_circle(927, 498, 18, *state_color, filled=False)
        draw_line(927, 498, 927, 498 + int(14 * (1 - clock.cooldown_ratio)), *state_color)
        if message_time > 0:
            draw_rectangle(18, 10, 900, 46, 8, 18, 29, 178, True)
            font.draw(28, 24, message, (255, 216, 149) if not complete else (151, 231, 191))
        if transition_flash > 0:
            alpha = int(150 * transition_flash / 0.2)
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 255, 249, 220, alpha, True)
        if death_timer > 0:
            draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 12, 22, 205, True)
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 18, "사망했습니다", (255, 126, 132))
            font.draw(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 18, "현재 맵 입구로 되돌아갑니다...", (230, 220, 197))
        update_canvas()

    audio.stop()
    close_canvas()


if __name__ == "__main__":
    main()
