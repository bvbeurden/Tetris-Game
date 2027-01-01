import random
import pygame


pygame.init()

CELL_SIZE = 30
COLS = 10
ROWS = 20
BOARD_X = 30
BOARD_Y = 30
PANEL_WIDTH = 180
WIDTH = BOARD_X * 2 + COLS * CELL_SIZE + PANEL_WIDTH
HEIGHT = BOARD_Y * 2 + ROWS * CELL_SIZE
FPS = 60

BLACK = (18, 18, 24)
GRID = (42, 44, 54)
WHITE = (235, 235, 240)
COLORS = {
	"I": (50, 210, 220),
	"O": (240, 205, 55),
	"T": (165, 80, 210),
	"S": (75, 195, 95),
	"Z": (225, 75, 75),
	"J": (70, 110, 220),
	"L": (235, 145, 55),
}

SHAPES = {
	"I": ["....", "####", "....", "...."],
	"O": [".##.", ".##.", "....", "...."],
	"T": [".#..", "###.", "....", "...."],
	"S": [".##.", "##..", "....", "...."],
	"Z": ["##..", ".##.", "....", "...."],
	"J": ["#...", "###.", "....", "...."],
	"L": ["..#.", "###.", "....", "...."],
}


class Piece:
	def __init__(self, kind=None):
		self.kind = kind or random.choice(list(SHAPES))
		self.matrix = [list(row) for row in SHAPES[self.kind]]
		self.x = COLS // 2 - 2
		self.y = -1

	def cells(self):
		return [
			(self.x + x, self.y + y)
			for y, row in enumerate(self.matrix)
			for x, cell in enumerate(row)
			if cell == "#"
		]

	def rotate(self):
		self.matrix = [list(row) for row in zip(*self.matrix[::-1])]


def collides(board, piece, dx=0, dy=0):
	for x, y in piece.cells():
		x += dx
		y += dy
		if x < 0 or x >= COLS or y >= ROWS:
			return True
		if y >= 0 and board[y][x] is not None:
			return True
	return False


def clear_lines(board):
	remaining = [row for row in board if any(cell is None for cell in row)]
	cleared = ROWS - len(remaining)
	return [[None] * COLS for _ in range(cleared)] + remaining, cleared


def new_game():
	return [[None for _ in range(COLS)] for _ in range(ROWS)], Piece(), Piece(), 0, 0, False


def main():
	screen = pygame.display.set_mode((WIDTH, HEIGHT))
	pygame.display.set_caption("Tetris")
	clock = pygame.time.Clock()
	font = pygame.font.Font(None, 30)
	small_font = pygame.font.Font(None, 21)
	board, current, next_piece, score, lines, game_over = new_game()
	fall_timer = 0
	fall_delay = 250
	key_repeat = 0

	def try_rotate(piece, grid):
		old_matrix = piece.matrix
		piece.rotate()
		for offset in (0, -1, 1, -2, 2):
			if not collides(grid, piece, dx=offset):
				piece.x += offset
				return
		piece.matrix = old_matrix

	def lock_piece():
		nonlocal board, current, next_piece, score, lines, game_over, fall_delay
		for x, y in current.cells():
			if y < 0:
				game_over = True
				return
			board[y][x] = COLORS[current.kind]
		board, cleared = clear_lines(board)
		score += (0, 100, 300, 500, 800)[cleared] * max(1, (lines // 10) + 1)
		lines += cleared
		fall_delay = max(80, 250 - lines * 2)
		current = next_piece
		current.x = COLS // 2 - 2
		current.y = -1
		next_piece = Piece()
		if collides(board, current):
			game_over = True

	def draw_cell(x, y, color, size=CELL_SIZE):
		rect = pygame.Rect(x, y, size, size)
		pygame.draw.rect(screen, color, rect.inflate(-2, -2), border_radius=4)
		pygame.draw.line(screen, tuple(min(255, c + 35) for c in color),
						 (x + 4, y + 4), (x + size - 5, y + 4), 2)

	running = True
	while running:
		dt = clock.tick(FPS)
		fall_timer += dt
		key_repeat += dt

		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_ESCAPE:
					running = False
				elif game_over and event.key in (pygame.K_RETURN, pygame.K_SPACE):
					board, current, next_piece, score, lines, game_over = new_game()
					fall_timer = 0
				elif not game_over:
					if event.key in (pygame.K_LEFT, pygame.K_a) and not collides(board, current, dx=-1):
						current.x -= 1
					elif event.key in (pygame.K_RIGHT, pygame.K_d) and not collides(board, current, dx=1):
						current.x += 1
					elif event.key in (pygame.K_UP, pygame.K_w, pygame.K_x):
						try_rotate(current, board)
					elif event.key == pygame.K_z:
						current.matrix = [list(row) for row in current.matrix[::-1]]
						try_rotate(current, board)
					elif event.key == pygame.K_SPACE:
						while not collides(board, current, dy=1):
							current.y += 1
						lock_piece()
					elif event.key in (pygame.K_DOWN, pygame.K_s):
						if not collides(board, current, dy=1):
							current.y += 1
							score += 1

		keys = pygame.key.get_pressed()
		if not game_over and key_repeat >= 110:
			if keys[pygame.K_LEFT] or keys[pygame.K_a]:
				if not collides(board, current, dx=-1):
					current.x -= 1
			elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
				if not collides(board, current, dx=1):
					current.x += 1
			key_repeat = 0

		if not game_over and fall_timer >= (45 if keys[pygame.K_DOWN] or keys[pygame.K_s] else fall_delay):
			fall_timer = 0
			if not collides(board, current, dy=1):
				current.y += 1
				if keys[pygame.K_DOWN] or keys[pygame.K_s]:
					score += 1
			else:
				lock_piece()

		screen.fill(BLACK)
		board_rect = pygame.Rect(BOARD_X, BOARD_Y, COLS * CELL_SIZE, ROWS * CELL_SIZE)
		pygame.draw.rect(screen, (25, 27, 35), board_rect)
		for y in range(ROWS):
			for x in range(COLS):
				pygame.draw.rect(screen, GRID,
								 (BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE,
								  CELL_SIZE, CELL_SIZE), 1)
				if board[y][x] is not None:
					draw_cell(BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE, board[y][x])

		if not game_over:
			for x, y in current.cells():
				if y >= 0:
					draw_cell(BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE,
							  COLORS[current.kind])

		panel_x = BOARD_X + COLS * CELL_SIZE + 22
		screen.blit(font.render("TETRIS", True, WHITE), (panel_x, BOARD_Y + 4))
		screen.blit(small_font.render("SCORE", True, (165, 170, 185)), (panel_x, BOARD_Y + 55))
		screen.blit(font.render(str(score), True, WHITE), (panel_x, BOARD_Y + 78))
		screen.blit(small_font.render("LINES", True, (165, 170, 185)), (panel_x, BOARD_Y + 125))
		screen.blit(font.render(str(lines), True, WHITE), (panel_x, BOARD_Y + 148))
		screen.blit(small_font.render("NEXT", True, (165, 170, 185)), (panel_x, BOARD_Y + 200))
		for y, row in enumerate(SHAPES[next_piece.kind]):
			for x, cell in enumerate(row):
				if cell == "#":
					draw_cell(panel_x + 12 + x * 22, BOARD_Y + 235 + y * 22,
							  COLORS[next_piece.kind], 22)
		controls = ["MOVE:  Left/Right Arrow", "ROTATE:  Up Arrow / X", "ROTATE BACK:  Z", "SOFT DROP:  Down Arrow", "HARD DROP:  Space"]
		screen.blit(small_font.render("CONTROLS", True, (165, 170, 185)), (panel_x, BOARD_Y + 360))
		for i, text in enumerate(controls):
			screen.blit(small_font.render(text, True, (165, 170, 185)),
						(panel_x, BOARD_Y + 400 + i * 25))

		if game_over:
			overlay = pygame.Surface((COLS * CELL_SIZE, ROWS * CELL_SIZE), pygame.SRCALPHA)
			overlay.fill((0, 0, 0, 175))
			screen.blit(overlay, (BOARD_X, BOARD_Y))
			title = font.render("GAME OVER", True, WHITE)
			hint = small_font.render("Enter to restart", True, WHITE)
			screen.blit(title, title.get_rect(center=board_rect.center))
			screen.blit(hint, hint.get_rect(center=(board_rect.centerx, board_rect.centery + 32)))

		pygame.display.flip()

	pygame.quit()


if __name__ == "__main__":
	main()
