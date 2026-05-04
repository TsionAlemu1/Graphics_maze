import pygame
import random

# =========================
# ⚙️ SETTINGS
# =========================
ROWS, COLS = 20, 20
CELL_SIZE = 25

WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE
UI_HEIGHT = 80

CHALLENGE_MODE = False  # Bonus mode

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT + UI_HEIGHT))
pygame.display.set_caption("Maze Generator & Solver")

# =========================
# 🧱 DATA STRUCTURES
# =========================
northWall = [[1]*COLS for _ in range(ROWS)]
eastWall  = [[1]*COLS for _ in range(ROWS)]
visited   = [[False]*COLS for _ in range(ROWS)]

dirs = [(-1,0),(1,0),(0,-1),(0,1)]

# =========================
# 🔘 BUTTON CLASS
# =========================
class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text

    def draw(self, screen):
        mouse = pygame.mouse.get_pos()
        color = (170,170,170) if self.rect.collidepoint(mouse) else (200,200,200)

        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, (0,0,0), self.rect, 2)

        font = pygame.font.SysFont(None, 28)
        txt = font.render(self.text, True, (0,0,0))
        screen.blit(txt, (self.rect.x + 10, self.rect.y + 10))

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# =========================
# 🔘 CREATE BUTTONS
# =========================
btn_generate = Button(20, HEIGHT + 20, 120, 40, "Generate")
btn_solve    = Button(160, HEIGHT + 20, 120, 40, "Solve")
btn_reset    = Button(300, HEIGHT + 20, 120, 40, "Reset")
btn_challenge= Button(440, HEIGHT + 20, 140, 40, "Challenge")

# =========================
# 🧠 HELPERS
# =========================
def valid(r,c):
    return 0 <= r < ROWS and 0 <= c < COLS

def remove_wall(r1,c1,r2,c2):
    if r1 == r2:
        if c1 < c2:
            eastWall[r1][c1] = 0
        else:
            eastWall[r2][c2] = 0
    else:
        if r1 < r2:
            northWall[r2][c2] = 0
        else:
            northWall[r1][c1] = 0

# =========================
# 🎨 DRAW FUNCTIONS
# =========================
def draw_ui():
    pygame.draw.rect(screen, (220,220,220), (0, HEIGHT, WIDTH, UI_HEIGHT))
    btn_generate.draw(screen)
    btn_solve.draw(screen)
    btn_reset.draw(screen)
    btn_challenge.draw(screen)

def draw_maze():
    screen.fill((255,255,255))

    for r in range(ROWS):
        for c in range(COLS):
            x = c * CELL_SIZE
            y = r * CELL_SIZE

            if northWall[r][c]:
                pygame.draw.line(screen, (0,0,0), (x,y), (x+CELL_SIZE,y))

            if eastWall[r][c]:
                pygame.draw.line(screen, (0,0,0), (x+CELL_SIZE,y), (x+CELL_SIZE,y+CELL_SIZE))

            if r == ROWS-1:
                pygame.draw.line(screen, (0,0,0), (x,y+CELL_SIZE),(x+CELL_SIZE,y+CELL_SIZE))

            if c == 0:
                pygame.draw.line(screen, (0,0,0), (x,y),(x,y+CELL_SIZE))

    draw_ui()
    pygame.display.update()

# =========================
# 🔥 MAZE GENERATION (DFS + "Eating")
# =========================
def generate_maze():
    global visited

    visited = [[False]*COLS for _ in range(ROWS)]

    stack = [(0,0)]
    visited[0][0] = True

    while stack:
        r,c = stack[-1]

        neighbors = []
        for dr,dc in dirs:
            nr,nc = r+dr, c+dc
            if valid(nr,nc):
                neighbors.append((nr,nc))

        # Separate unvisited neighbors
        unvisited = [(nr,nc) for nr,nc in neighbors if not visited[nr][nc]]

        if unvisited:
            nr,nc = random.choice(unvisited)
            remove_wall(r,c,nr,nc)
            visited[nr][nc] = True
            stack.append((nr,nc))

        else:
            # 🔥 Challenge: break walls even with visited cells
            if CHALLENGE_MODE:
                possible = neighbors
                nr,nc = random.choice(possible)

                # Only remove wall sometimes
                if random.randint(1,20) == 1:
                    remove_wall(r,c,nr,nc)

            stack.pop()

        draw_maze()

        # 🔴 eating mouse
        pygame.draw.circle(screen, (255,0,0),
                           (c*CELL_SIZE+CELL_SIZE//2, r*CELL_SIZE+CELL_SIZE//2),
                           CELL_SIZE//4)

        pygame.display.update()
        pygame.time.delay(10)
# =========================
# 🧭 SOLVER (Backtracking)
# =========================
def solve_maze():
    stack = [(0,0)]
    visited2 = [[False]*COLS for _ in range(ROWS)]

    while stack:
        r,c = stack[-1]
        visited2[r][c] = True

        draw_maze()

        # 🔴 Current position
        pygame.draw.circle(screen, (255,0,0),
                           (c*CELL_SIZE+CELL_SIZE//2, r*CELL_SIZE+CELL_SIZE//2),
                           CELL_SIZE//4)

        pygame.display.update()
        pygame.time.delay(30)

        if (r,c) == (ROWS-1, COLS-1):
            return

        moved = False

        for dr,dc in dirs:
            nr,nc = r+dr, c+dc
            if valid(nr,nc) and not visited2[nr][nc]:

                if dr == -1 and northWall[r][c]==0:
                    stack.append((nr,nc)); moved=True; break
                if dr == 1 and northWall[nr][nc]==0:
                    stack.append((nr,nc)); moved=True; break
                if dc == 1 and eastWall[r][c]==0:
                    stack.append((nr,nc)); moved=True; break
                if dc == -1 and eastWall[nr][nc]==0:
                    stack.append((nr,nc)); moved=True; break

        if not moved:
            # 🔵 Dead end
            pygame.draw.circle(screen, (0,0,255),
                               (c*CELL_SIZE+CELL_SIZE//2, r*CELL_SIZE+CELL_SIZE//2),
                               CELL_SIZE//4)

            pygame.display.update()
            pygame.time.delay(30)
            stack.pop()

# =========================
# ♻️ RESET
# =========================
def reset_maze():
    global northWall, eastWall, visited

    northWall = [[1]*COLS for _ in range(ROWS)]
    eastWall  = [[1]*COLS for _ in range(ROWS)]
    visited   = [[False]*COLS for _ in range(ROWS)]

    draw_maze()

# =========================
# 🚀 MAIN LOOP
# =========================
running = True
draw_maze()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if btn_generate.is_clicked(pos):
                reset_maze()
                generate_maze()

            elif btn_solve.is_clicked(pos):
                solve_maze()

            elif btn_reset.is_clicked(pos):
                reset_maze()

            elif btn_challenge.is_clicked(pos):
                CHALLENGE_MODE = not CHALLENGE_MODE
                print("Challenge Mode:", CHALLENGE_MODE)

pygame.quit()