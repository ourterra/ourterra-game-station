"""Gem Run: collect as many gems as you can before the time runs out.

    python main.py
    python main.py --autoplay --frames 600 --screenshot shot.png   # self-test

The loop is async so that pygbag can build the same file for the browser.
"""
import argparse
import asyncio
import sys

import pygame

from game.rules import Config, Round, autopilot

FPS = 60
BACKGROUND = (23, 28, 41)
PLAYER_COLOR = (89, 191, 255)
GEM_COLOR = (255, 204, 64)


def options(argv):
    parser = argparse.ArgumentParser(description="Gem Run")
    parser.add_argument("--autoplay", action="store_true", help="the game plays itself")
    parser.add_argument("--frames", type=int, default=0, help="quit after this many frames")
    parser.add_argument("--screenshot", help="save the last frame to this PNG")
    args, _ = parser.parse_known_args(argv)
    return args


def read_intent(keys, sticks, pointer, player):
    dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
    dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
    for stick in sticks.values():
        x, y = stick.get_axis(0), stick.get_axis(1)
        if x * x + y * y > 0.04:
            dx, dy = dx + x, dy + y
    if pointer is not None:  # mouse button or finger held: move toward it
        px, py = pointer[0] - player[0], pointer[1] - player[1]
        distance = (px * px + py * py) ** 0.5
        if distance > 8:
            dx, dy = px / distance, py / distance
    return dx, dy


def draw(screen, font, round_):
    config = round_.config
    screen.fill(BACKGROUND)
    size = config.gem_size
    for x, y in round_.gems:
        pygame.draw.rect(screen, GEM_COLOR, pygame.Rect(x - size / 2, y - size / 2, size, size))
    size = config.player_size
    x, y = round_.player
    pygame.draw.rect(screen, PLAYER_COLOR, pygame.Rect(x - size / 2, y - size / 2, size, size))
    if round_.finished:
        label = f"Time! You got {round_.score} gems. Enter, tap or A to play again."
    else:
        label = f"Gems {round_.score}   Time {int(round_.time_left + 0.999)}"
    text = font.render(label, True, (255, 255, 255))
    screen.blit(text, text.get_rect(midtop=(config.width / 2, 12)))


async def main(argv=()):
    args = options(argv)
    pygame.init()
    config = Config()
    # SCALED keeps the 800x600 picture and letterboxes it in any window size.
    flags = 0 if args.frames else pygame.SCALED | pygame.RESIZABLE
    screen = pygame.display.set_mode((config.width, config.height), flags)
    pygame.display.set_caption("Gem Run")
    font = pygame.font.Font(None, 30)
    clock = pygame.time.Clock()
    round_ = Round(config)
    sticks = {}
    step = 1.0 / FPS
    lag = 0.0
    frame = 0
    running = True
    while running:
        again = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.JOYDEVICEADDED:
                stick = pygame.joystick.Joystick(event.device_index)
                sticks[stick.get_instance_id()] = stick
            elif event.type == pygame.JOYDEVICEREMOVED:
                sticks.pop(event.instance_id, None)
            elif event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_r):
                again = True
            elif event.type == pygame.JOYBUTTONDOWN and event.button == 0:
                again = True
            elif event.type == pygame.MOUSEBUTTONDOWN:
                again = True
        if again and round_.finished:
            round_.restart()

        # A fixed step keeps the rules identical on fast and slow machines.
        elapsed = clock.tick(0 if args.frames else FPS) / 1000.0
        lag = min(lag + (step if args.frames else elapsed), 0.25)
        pointer = pygame.mouse.get_pos() if pygame.mouse.get_pressed()[0] else None
        while lag >= step:
            if args.autoplay:
                intent = autopilot(round_)
            else:
                intent = read_intent(pygame.key.get_pressed(), sticks, pointer, round_.player)
            round_.step(step, intent)
            lag -= step

        draw(screen, font, round_)
        pygame.display.flip()
        frame += 1
        if args.frames and frame >= args.frames:
            running = False
        await asyncio.sleep(0)  # hands control to the browser in web builds

    if args.screenshot:
        pygame.image.save(screen, args.screenshot)
    if args.frames:
        print(f"GEMRUN done: score {round_.score}, frames {frame}")
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
