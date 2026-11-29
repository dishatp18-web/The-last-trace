import pygame
import math
import asyncio

# ==========================================
# 1. SETUP & CONSTANTS
# ==========================================
pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 1024, 768
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("FALLEN HORIZON 2026 // THE LAST TRACE")
clock = pygame.time.Clock()

# --- COLORFUL PALETTE ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (230, 57, 70)
YELLOW = (255, 209, 102)
DARK_SLATE = (17, 24, 39)
FLOOR_COLOR = (30, 41, 59)
WALL_COLOR = (15, 23, 42)
WALL_TOP = (51, 65, 85)
GREEN = (42, 157, 143)
CYAN = (76, 201, 240)
PURPLE = (114, 9, 183)
ORANGE = (247, 127, 0)
DOOR_COLOR = (139, 69, 19)

TILE_SIZE = 45
FONT_CACHE = {}


def get_font(size, bold=False):
    key = (size, bold)
    if key not in FONT_CACHE:
        font = pygame.font.Font(None, size)
        if bold:
            font.set_bold(True)
        FONT_CACHE[key] = font
    return FONT_CACHE[key]


def create_initial_map():
    return [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 10, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 11, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 20, 0, 0, 0, 0, 0, 0, 0, 0, 12, 0, 0, 0, 0, 0, 0, 0, 0, 0, 21, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 22, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ]


MAP = create_initial_map()
MAP_W, MAP_H = len(MAP[0]), len(MAP)

player_x, player_y = 2 * TILE_SIZE, 5 * TILE_SIZE
player_speed = 4
player_radius = 12
walk_animation = 0

game_state = "TUTORIAL"
clues_found = []
current_suspect = None
suspect_reply = ""
ui_message = ""
ui_sub_message = ""

SUSPECTS = {
    20: {
        "name": "Maya (Lab Lead)",
        "color": PURPLE,
        "alibi": "I was in the Server Room all afternoon. I never touched the Chronos prototype.",
        "dialogue": [
            "1. 'Where were you at 16:30?'",
            "2. 'I found the shattered pod.'",
            "3. 'The clock was tampered with. You're lying.'",
        ],
        "confession": "MAYA CONFESSES: 'Fine! I was in the lab. But I was setting up a distraction. Someone else took it!'",
    },
    21: {
        "name": "Leo (Janitor)",
        "color": ORANGE,
        "alibi": "I was mopping the hallway until 17:00. I didn't see anything.",
        "dialogue": [
            "1. 'Did you see anyone enter the lab?'",
            "2. 'I found muddy footprints.'",
            "3. 'Your mop is completely dry.'",
        ],
        "confession": "LEO CONFESSES: 'Okay, okay! I wasn't mopping. I was hiding in the courtyard, but I didn't steal anything!'",
    },
    22: {
        "name": "Sarah (IT Tech)",
        "color": CYAN,
        "alibi": "I was fixing the server racks in the basement. I have the log to prove it.",
        "dialogue": [
            "1. 'What time did you finish?'",
            "2. 'I found the broken pod.'",
            "3. 'The security cameras flickered at 16:44.'",
        ],
        "confession": "SARAH CONFESSES: 'Alright, I was in the lab. I saw Maya messing with the pod, but she didn't steal it. She was hiding something else.'",
    },
}


def reset_game():
    global MAP, player_x, player_y, game_state, clues_found, current_suspect, suspect_reply, ui_message, ui_sub_message, walk_animation
    MAP = create_initial_map()
    player_x, player_y = 2 * TILE_SIZE, 5 * TILE_SIZE
    walk_animation = 0
    clues_found = []
    current_suspect = None
    suspect_reply = ""
    game_state = "EXPLORE"
    ui_message = "Find 3 pieces of evidence. Interrogate the 3 suspects."
    ui_sub_message = "Press [F] once you have all 3 clues to piece together the final truth."


def draw_wrapped_text(surface, text, font, color, x, y, max_width, line_height=28):
    words = text.split(" ")
    line = ""
    curr_y = y
    for word in words:
        test_line = f"{line}{word} ".strip()
        if font.size(test_line)[0] <= max_width:
            line = test_line
        else:
            if line:
                surface.blit(font.render(line, True, color), (x, curr_y))
                curr_y += line_height
            line = word
    if line:
        surface.blit(font.render(line, True, color), (x, curr_y))
        curr_y += line_height
    return curr_y


def check_collision(nx, ny):
    p_min_x = int((nx - player_radius) // TILE_SIZE)
    p_max_x = int((nx + player_radius) // TILE_SIZE)
    p_min_y = int((ny - player_radius) // TILE_SIZE)
    p_max_y = int((ny + player_radius) // TILE_SIZE)
    for y in range(p_min_y, p_max_y + 1):
        for x in range(p_min_x, p_max_x + 1):
            if 0 <= y < MAP_H and 0 <= x < MAP_W:
                if MAP[y][x] in [1, 2]:
                    return True
    return False


def get_nearby_interaction():
    grid_x = int(player_x // TILE_SIZE)
    grid_y = int(player_y // TILE_SIZE)
    for y in range(max(0, grid_y - 1), min(MAP_H, grid_y + 2)):
        for x in range(max(0, grid_x - 1), min(MAP_W, grid_x + 2)):
            tile = MAP[y][x]
            if tile in [2, 10, 11, 12, 20, 21, 22]:
                center_x = (x * TILE_SIZE) + (TILE_SIZE // 2)
                center_y = (y * TILE_SIZE) + (TILE_SIZE // 2)
                dist = math.hypot(center_x - player_x, center_y - player_y)
                if dist < TILE_SIZE * 1.5:
                    return tile, x, y
    return None, None, None


def draw_stickman(px, py, color, name="", is_player=False):
    pygame.draw.circle(screen, color, (int(px), int(py) - 15), 8)
    pygame.draw.circle(screen, BLACK, (int(px), int(py) - 15), 8, 1)
    pygame.draw.line(screen, color, (px, py - 7), (px, py + 12), 3)
    pygame.draw.line(screen, color, (px - 8, py - 2), (px + 8, py - 2), 3)
    if is_player and walk_animation > 0:
        pygame.draw.line(screen, color, (px, py + 12), (px - 6, py + 22), 3)
        pygame.draw.line(screen, color, (px, py + 12), (px + 6, py + 22), 3)
    else:
        pygame.draw.line(screen, color, (px, py + 12), (px - 4, py + 22), 3)
        pygame.draw.line(screen, color, (px, py + 12), (px + 4, py + 22), 3)
    if name:
        font = get_font(20, bold=True)
        text = font.render(name, True, WHITE)
        screen.blit(text, (px - text.get_width() // 2, py - 45))


def draw_world():
    for y in range(MAP_H):
        for x in range(MAP_W):
            tile = MAP[y][x]
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            if tile == 1:
                pygame.draw.rect(screen, WALL_COLOR, rect)
                pygame.draw.rect(screen, WALL_TOP, (x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, 10))
            elif tile == 2:
                pygame.draw.rect(screen, DOOR_COLOR, rect)
                pygame.draw.rect(screen, BLACK, rect, 2)
                pygame.draw.circle(screen, YELLOW, (rect.centerx, rect.centery), 4)
            else:
                pygame.draw.rect(screen, FLOOR_COLOR, rect)
                pygame.draw.rect(screen, DARK_SLATE, rect, 1)
                if tile == 10:
                    pygame.draw.circle(screen, RED, (rect.centerx, rect.centery), 16)
                    pygame.draw.circle(screen, WHITE, (rect.centerx, rect.centery), 16, 2)
                    pygame.draw.line(screen, BLACK, (rect.centerx - 8, rect.centery - 8), (rect.centerx + 8, rect.centery + 8), 3)
                elif tile == 11:
                    pygame.draw.rect(screen, YELLOW, (rect.centerx - 15, rect.centery - 15, 30, 30))
                    pygame.draw.rect(screen, WHITE, (rect.centerx - 15, rect.centery - 15, 30, 30), 2)
                elif tile == 12:
                    pygame.draw.ellipse(screen, (120, 70, 20), (rect.centerx - 10, rect.centery - 15, 12, 20))
                    pygame.draw.ellipse(screen, (120, 70, 20), (rect.centerx + 2, rect.centery, 12, 20))

    for y in range(MAP_H):
        for x in range(MAP_W):
            tile = MAP[y][x]
            if tile in SUSPECTS:
                s_data = SUSPECTS[tile]
                draw_stickman(x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2 + 5, s_data["color"], s_data["name"].split()[0])

    draw_stickman(player_x, player_y, WHITE, "Echo", is_player=True)


def draw_ui():
    font = get_font(32, bold=True)
    small = get_font(24)

    hud_x = MAP_W * TILE_SIZE + 16
    if hud_x + 220 < WIDTH:
        pygame.draw.rect(screen, (10, 15, 25), (hud_x - 8, 12, WIDTH - hud_x - 4, 240))
        pygame.draw.rect(screen, YELLOW, (hud_x - 8, 12, WIDTH - hud_x - 4, 240), 2)
        screen.blit(font.render("CASE LOG", True, YELLOW), (hud_x + 4, 20))
        screen.blit(small.render(f"Clues: {len(clues_found)}/3", True, CYAN), (hud_x + 4, 52))
        for idx, clue in enumerate(clues_found):
            screen.blit(small.render(f"- {clue}", True, GREEN), (hud_x + 4, 82 + idx * 24))
        if len(clues_found) >= 3:
            screen.blit(small.render("Press [F] for", True, YELLOW), (hud_x + 4, 175))
            screen.blit(small.render("Final Twist!", True, RED), (hud_x + 4, 198))
    else:
        screen.blit(font.render("THE LAST TRACE // HORIZON INSTITUTE", True, YELLOW), (20, 12))
        screen.blit(small.render(f"EVIDENCE: {len(clues_found)}/3", True, WHITE), (20, 42))

    pygame.draw.rect(screen, BLACK, (0, HEIGHT - 100, WIDTH, 100))
    pygame.draw.rect(screen, YELLOW, (0, HEIGHT - 100, WIDTH, 3))
    draw_wrapped_text(screen, ui_message, small, WHITE, 20, HEIGHT - 90, WIDTH - 40, 24)
    if ui_sub_message:
        draw_wrapped_text(screen, ui_sub_message, small, CYAN, 20, HEIGHT - 42, WIDTH - 40, 22)

    if game_state == "EXPLORE":
        tile, _, _ = get_nearby_interaction()
        prompt = ""
        if tile == 2:
            prompt = "[E] Open Door"
        elif tile == 10:
            prompt = "[E] Examine Shattered Pod"
        elif tile == 11:
            prompt = "[E] Examine Tampered Clock"
        elif tile == 12:
            prompt = "[E] Examine Footprints"
        elif tile in [20, 21, 22]:
            prompt = "[E] Interrogate Suspect"
        if prompt:
            prompt_surf = small.render(prompt, True, YELLOW)
            screen.blit(prompt_surf, (WIDTH // 2 - prompt_surf.get_width() // 2, HEIGHT - 135))

    if game_state == "TUTORIAL":
        pygame.draw.rect(screen, BLACK, (100, 130, WIDTH - 200, HEIGHT - 260))
        pygame.draw.rect(screen, YELLOW, (100, 130, WIDTH - 200, HEIGHT - 260), 4)
        title = font.render("CASE BRIEFING: AGENT ECHO", True, YELLOW)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 155))
        instructions = [
            "The Chronos AI prototype has been stolen from Lab 4.",
            "You have 3 suspects: Maya, Leo, and Sarah.",
            "Find all 3 clues, question suspects, then press [F] to conclude.",
            "",
            "CONTROLS:",
            "W, A, S, D / Arrows - Move around the facility",
            "E - Interact with doors, clues, and suspects",
            "1, 2, 3 - Choose dialogue options in interrogations",
            "F - Trigger final deduction once you have 3 clues",
            "",
            "Press SPACE to begin your investigation.",
        ]
        for i, line in enumerate(instructions):
            color = WHITE if i < 4 else CYAN
            text = small.render(line, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 205 + i * 28))

    if game_state == "INTERROGATE" and current_suspect:
        box_w, box_h = WIDTH - 200, HEIGHT - 240
        pygame.draw.rect(screen, (10, 10, 15), (100, 90, box_w, box_h))
        pygame.draw.rect(screen, current_suspect["color"], (100, 90, box_w, box_h), 4)
        title = font.render(f"INTERROGATION: {current_suspect['name']}", True, current_suspect["color"])
        screen.blit(title, (120, 110))

        next_y = draw_wrapped_text(screen, f"Alibi: {current_suspect['alibi']}", small, WHITE, 120, 155, box_w - 40, 26)
        opt_y = max(next_y + 15, 250)
        for i, opt in enumerate(current_suspect["dialogue"]):
            color = YELLOW if i == 0 else WHITE
            screen.blit(small.render(opt, True, color), (120, opt_y + i * 32))

        if suspect_reply:
            draw_wrapped_text(screen, suspect_reply, small, GREEN, 120, opt_y + 110, box_w - 40, 25)

        screen.blit(small.render("Press 1, 2, or 3 to respond. ESC to step back.", True, CYAN), (120, 90 + box_h - 36))

    if game_state == "TWIST":
        screen.fill((20, 0, 0))
        t1 = get_font(64, bold=True).render("YOU WERE THE THIEF.", True, WHITE)
        t2 = get_font(30).render("You investigated your own crime. The Chronos chip was in your bag all along.", True, WHITE)
        t3 = get_font(24).render("ENDING: THE THIEF'S LAMENT. Press [R] to play again or [ESC] to quit.", True, YELLOW)
        screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, HEIGHT // 2 - 90))
        screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, HEIGHT // 2 + 10))
        screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, HEIGHT // 2 + 70))


# ==========================================
# 4. MAIN GAME LOOP (ASYNC FOR WEB)
# ==========================================
async def main():
    global player_x, player_y, game_state, ui_message, ui_sub_message, clues_found, current_suspect, suspect_reply, walk_animation

    running = True
    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state == "INTERROGATE":
                        game_state = "EXPLORE"
                        current_suspect = None
                        suspect_reply = ""
                        ui_message = "You step back from the interrogation."
                        ui_sub_message = ""
                    else:
                        running = False

                elif game_state == "TUTORIAL" and event.key == pygame.K_SPACE:
                    game_state = "EXPLORE"
                    ui_message = "Find 3 pieces of evidence. Interrogate the 3 suspects."
                    ui_sub_message = ""

                elif game_state == "EXPLORE":
                    if event.key == pygame.K_e:
                        tile, tx, ty = get_nearby_interaction()
                        if tile == 2:
                            MAP[ty][tx] = 0
                            ui_message = "You opened the door."
                            ui_sub_message = ""
                        elif tile == 10:
                            MAP[ty][tx] = 0
                            if "Shattered Pod" not in clues_found:
                                clues_found.append("Shattered Pod")
                                ui_message = "FOUND EVIDENCE: Shattered Pod."
                                ui_sub_message = "Glass fragments and scorched wiring near the containment unit."
                        elif tile == 11:
                            MAP[ty][tx] = 0
                            if "Tampered Clock" not in clues_found:
                                clues_found.append("Tampered Clock")
                                ui_message = "FOUND EVIDENCE: Tampered Clock."
                                ui_sub_message = "The lab wall clock was forced to 16:30."
                        elif tile == 12:
                            MAP[ty][tx] = 0
                            if "Muddy Footprints" not in clues_found:
                                clues_found.append("Muddy Footprints")
                                ui_message = "FOUND EVIDENCE: Muddy Footprints."
                                ui_sub_message = "Fresh outdoor mud tracks leading away from the corridor."
                        elif tile in [20, 21, 22]:
                            current_suspect = SUSPECTS[tile]
                            suspect_reply = ""
                            game_state = "INTERROGATE"
                            ui_message = f"You confront {current_suspect['name']}."
                            ui_sub_message = ""

                    elif event.key == pygame.K_f:
                        if len(clues_found) >= 3:
                            game_state = "TWIST"
                        else:
                            ui_message = f"You only have {len(clues_found)}/3 clues so far."
                            ui_sub_message = "Collect all 3 clues before making your final deduction."

                elif game_state == "INTERROGATE" and current_suspect:
                    if event.key == pygame.K_1:
                        suspect_reply = f"{current_suspect['name']}: 'I already told you, I was exactly where I said I was.'"
                        ui_message = suspect_reply
                    elif event.key == pygame.K_2:
                        if "Shattered Pod" in clues_found:
                            suspect_reply = f"{current_suspect['name']} stumbles: 'The pod... I saw it broken!'"
                        else:
                            suspect_reply = f"{current_suspect['name']}: 'What pod?'"
                        ui_message = suspect_reply
                    elif event.key == pygame.K_3:
                        if len(clues_found) >= 2:
                            suspect_reply = current_suspect["confession"]
                            ui_message = suspect_reply
                            ui_sub_message = "You realize... if they were distracted, who actually took the chip?"
                        else:
                            suspect_reply = f"{current_suspect['name']}: 'You have no proof of that.'"
                            ui_message = suspect_reply

                elif game_state == "TWIST" and event.key == pygame.K_r:
                    reset_game()

        if game_state == "EXPLORE":
            keys = pygame.key.get_pressed()
            dx, dy = 0.0, 0.0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy -= player_speed * dt * 60
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy += player_speed * dt * 60
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx -= player_speed * dt * 60
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx += player_speed * dt * 60

            if dx != 0 or dy != 0:
                walk_animation = (walk_animation + 1) % 20
            else:
                walk_animation = 0

            if dx != 0 and not check_collision(player_x + dx, player_y):
                player_x += dx
            if dy != 0 and not check_collision(player_x, player_y + dy):
                player_y += dy

        screen.fill(BLACK)
        if game_state in ["EXPLORE", "INTERROGATE", "TUTORIAL"]:
            draw_world()
        draw_ui()

        pygame.display.flip()
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())