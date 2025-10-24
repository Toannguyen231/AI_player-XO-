import pygame
import sys
import json
from ai_player import AIPlayer

# --- 1. Cấu hình & Hằng số ---
BOARD_SIZE = 15
CELL_SIZE = 40
WINDOW_WIDTH = BOARD_SIZE * CELL_SIZE
WINDOW_HEIGHT = BOARD_SIZE * CELL_SIZE + 100

# Màu sắc
WHITE = (255, 255, 255); BLACK = (0, 0, 0); GRAY = (200, 200, 200)
RED = (255, 0, 0); BLUE = (0, 0, 255); GREEN = (0, 150, 0)
BOARD_COLOR = (210, 180, 140) # Màu gỗ cho bàn cờ
BACKGROUND_COLOR = (245, 245, 220) # Màu nền cho phần thông báo

# Trạng thái ô cờ
EMPTY = 0; PLAYER_X = 1; PLAYER_O = 2

LEADERBOARD_FILE = "leaderboard.json"

# --- 2. Khởi tạo Pygame và tài nguyên ---
pygame.init()
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Cờ Caro AI - Gomoku")
font_main = pygame.font.SysFont("tahoma", 22); font_msg = pygame.font.SysFont("tahoma", 18)
font_title = pygame.font.SysFont("tahoma", 50, bold=True); font_input = pygame.font.SysFont("tahoma", 28)

# --- 3. Lớp Board ---
class Board:
    def __init__(self):
        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_player = PLAYER_X
        self.game_over = False; self.winner = EMPTY
        self.moves_history = []

    def make_move(self, row, col):
        if self.board[row][col] == EMPTY and not self.game_over:
            self.board[row][col] = self.current_player
            self.moves_history.append((row, col, self.current_player))
            if self.check_win(row, col):
                self.game_over = True; self.winner = self.current_player
            elif self.check_draw():
                self.game_over = True
            else:
                self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
            return True
        return False

    def check_win(self, r, c):
        player = self.board[r][c]
        if player == EMPTY: return False
        for dr, dc in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            count = 1
            for i in range(1, 5):
                nr, nc = r + dr * i, c + dc * i
                if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == player): break
                count += 1
            for i in range(1, 5):
                nr, nc = r - dr * i, c - dc * i
                if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == player): break
                count += 1
            if count >= 5: return True
        return False

    def check_draw(self):
        return all(self.board[r][c] != EMPTY for r in range(BOARD_SIZE) for c in range(BOARD_SIZE))

    def draw(self, p1_name, p2_name, back_button_rect, ai_thinking=False):
        # 1. Vẽ nền và lưới bàn cờ
        screen.fill(BACKGROUND_COLOR)
        pygame.draw.rect(screen, BOARD_COLOR, (0, 0, WINDOW_WIDTH, WINDOW_WIDTH))

        for i in range(BOARD_SIZE):
            pygame.draw.line(screen, BLACK, (i*CELL_SIZE + CELL_SIZE//2, CELL_SIZE//2), (i*CELL_SIZE + CELL_SIZE//2, WINDOW_WIDTH-CELL_SIZE//2))
            pygame.draw.line(screen, BLACK, (CELL_SIZE//2, i*CELL_SIZE + CELL_SIZE//2), (WINDOW_WIDTH-CELL_SIZE//2, i*CELL_SIZE + CELL_SIZE//2))

        # 2. Vẽ các quân cờ
        radius = CELL_SIZE // 2 - 4
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                center = (c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2)
                if self.board[r][c] == PLAYER_X:
                    pygame.draw.circle(screen, BLACK, center, radius)
                elif self.board[r][c] == PLAYER_O:
                    pygame.draw.circle(screen, WHITE, center, radius)
                    pygame.draw.circle(screen, BLACK, center, radius, 2)

        # 3. Làm nổi bật nước đi cuối
        if self.moves_history:
            last_r, last_c, _ = self.moves_history[-1]
            center = (last_c * CELL_SIZE + CELL_SIZE // 2, last_r * CELL_SIZE + CELL_SIZE // 2)
            pygame.draw.circle(screen, RED, center, CELL_SIZE // 2 - 1, 2)

        self._draw_messages(p1_name, p2_name, ai_thinking, back_button_rect)
        pygame.display.flip()

    def _draw_messages(self, p1_name, p2_name, ai_thinking, back_button_rect):
        p1_text = font_main.render(f"{p1_name} (Đen)", True, BLACK)
        p2_text = font_main.render(f"{p2_name} (Trắng)", True, BLACK)
        screen.blit(p1_text, (10, WINDOW_WIDTH + 10))
        screen.blit(p2_text, (WINDOW_WIDTH - p2_text.get_width() - 10, WINDOW_WIDTH + 10))

        if self.current_player == PLAYER_X: pygame.draw.rect(screen, GREEN, (5, WINDOW_WIDTH + 8, p1_text.get_width() + 10, p1_text.get_height() + 4), 2)
        else: pygame.draw.rect(screen, GREEN, (WINDOW_WIDTH - p2_text.get_width() - 15, WINDOW_WIDTH + 8, p2_text.get_width() + 10, p2_text.get_height() + 4), 2)

        msg_y = WINDOW_WIDTH + 50
        if self.game_over:
            winner_name = p1_name if self.winner == PLAYER_X else p2_name
            message = f"{winner_name} đã chiến thắng!" if self.winner != EMPTY else "Trận đấu hòa!"
            draw_text(message, font_main, RED, screen, WINDOW_WIDTH / 2, msg_y)
            draw_text("Nhấn R để về Menu chính", font_msg, BLACK, screen, WINDOW_WIDTH / 2, msg_y + 30)
        elif ai_thinking:
            draw_text(f"{p2_name} đang suy nghĩ...", font_msg, BLUE, screen, WINDOW_WIDTH / 2, msg_y)

        # Vẽ nút "Về Menu"
        pygame.draw.rect(screen, GRAY, back_button_rect)
        draw_text('Về Menu', font_msg, BLACK, screen, back_button_rect.centerx, back_button_rect.centery)

# --- 4. Các hàm chức năng ---
def load_scores():
    try:
        with open(LEADERBOARD_FILE, 'r') as f: return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError): return {}

def save_score(winner_name, scores_data):
    if not winner_name or winner_name == "Bot": return
    scores_data[winner_name] = scores_data.get(winner_name, 0) + 1
    with open(LEADERBOARD_FILE, 'w') as f: json.dump(scores_data, f, indent=4)

def draw_text(text, font, color, surface, x, y, center=True):
    textobj = font.render(text, 1, color)
    textrect = textobj.get_rect(center=(x, y)) if center else textobj.get_rect(topleft=(x, y))
    surface.blit(textobj, textrect)

# --- 5. Các màn hình (Menu, Nhập tên, Bảng xếp hạng) ---
def main_menu():
    buttons = {
        'PVE': pygame.Rect(WINDOW_WIDTH/2 - 150, 250, 300, 50),
        'PVP': pygame.Rect(WINDOW_WIDTH/2 - 150, 320, 300, 50),
        'LEADERBOARD': pygame.Rect(WINDOW_WIDTH/2 - 150, 390, 300, 50)
    }
    while True:
        screen.fill(BACKGROUND_COLOR)
        draw_text('GOMOKU', font_title, BLACK, screen, WINDOW_WIDTH / 2, 100)
        for name, rect in buttons.items():
            pygame.draw.rect(screen, GRAY, rect)
            draw_text(name.replace('PVE', 'Chơi với AI').replace('PVP', 'Chơi 2 người').replace('LEADERBOARD', 'Bảng xếp hạng'), font_main, BLACK, screen, rect.centerx, rect.centery)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                for name, rect in buttons.items():
                    if rect.collidepoint(event.pos): return name
        pygame.display.update()

def name_input_screen(mode):
    p1_name, p2_name = "", ""
    input_box1 = pygame.Rect(WINDOW_WIDTH/2 - 200, 200, 400, 50)
    input_box2 = pygame.Rect(WINDOW_WIDTH/2 - 200, 300, 400, 50)
    active_box = 1
    while True:
        screen.fill(BACKGROUND_COLOR)
        draw_text("NHẬP TÊN NGƯỜI CHƠI", font_title, BLACK, screen, WINDOW_WIDTH / 2, 100)
        draw_text("Nhập tên Người chơi 1 (Đen):", font_main, BLACK, screen, WINDOW_WIDTH / 2, 180)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if active_box == 1 and mode == 'PVP': active_box = 2
                    else: return p1_name or "Player 1", p2_name or ("Bot" if mode == 'PVE' else "Player 2")
                elif event.key == pygame.K_BACKSPACE:
                    if active_box == 1: p1_name = p1_name[:-1]
                    else: p2_name = p2_name[:-1]
                else:
                    if len(p1_name if active_box == 1 else p2_name) < 15:
                        if active_box == 1: p1_name += event.unicode
                        else: p2_name += event.unicode
        
        pygame.draw.rect(screen, GREEN if active_box == 1 else GRAY, input_box1, 2)
        draw_text(p1_name, font_input, BLACK, screen, input_box1.centerx, input_box1.centery)
        
        if mode == 'PVP':
            draw_text("Nhập tên Người chơi 2 (Trắng):", font_main, BLACK, screen, WINDOW_WIDTH / 2, 280)
            pygame.draw.rect(screen, GREEN if active_box == 2 else GRAY, input_box2, 2)
            draw_text(p2_name, font_input, BLACK, screen, input_box2.centerx, input_box2.centery)
        
        pygame.display.update()

def leaderboard_screen():
    scores = sorted(load_scores().items(), key=lambda item: item[1], reverse=True)
    btn_back = pygame.Rect(WINDOW_WIDTH/2 - 100, WINDOW_HEIGHT - 70, 200, 50)
    while True:
        screen.fill(BACKGROUND_COLOR)
        draw_text('BẢNG XẾP HẠNG', font_title, BLACK, screen, WINDOW_WIDTH / 2, 70)
        y_pos = 150
        for i, (name, score) in enumerate(scores[:10]):
            draw_text(f"{i+1}. {name}: {score} trận thắng", font_main, BLACK, screen, WINDOW_WIDTH / 2, y_pos)
            y_pos += 40
        
        pygame.draw.rect(screen, GRAY, btn_back)
        draw_text('Quay lại', font_main, BLACK, screen, btn_back.centerx, btn_back.centery)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and btn_back.collidepoint(event.pos): return
        pygame.display.update()

# --- 6. Vòng lặp chính ---
def main():
    while True:
        game_mode = main_menu()
        if game_mode == 'LEADERBOARD':
            leaderboard_screen(); continue
            
        p1_name, p2_name = name_input_screen(game_mode)
        
        game_board = Board()
        ai_player = AIPlayer(PLAYER_O, depth=2)
        running_game, ai_turn_in_progress, score_saved = True, False, False
        scores_data = load_scores()
        
        back_to_menu_button = pygame.Rect(WINDOW_WIDTH / 2 - 75, WINDOW_HEIGHT - 40, 150, 30)

        while running_game:
            is_human_turn = (game_board.current_player == PLAYER_X) or (game_mode == 'PVP')
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_to_menu_button.collidepoint(event.pos):
                        running_game = False
                        continue

                    if is_human_turn and not game_board.game_over:
                        col, row = event.pos[0] // CELL_SIZE, event.pos[1] // CELL_SIZE
                        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE: game_board.make_move(row, col)

                if event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_board.game_over:
                    running_game = False

            if game_mode == 'PVE' and not game_board.game_over and game_board.current_player == PLAYER_O and not ai_turn_in_progress:
                ai_turn_in_progress = True
                game_board.draw(p1_name, p2_name, back_to_menu_button, ai_thinking=True)
                best_move = ai_player.find_best_move(game_board)
                if best_move: game_board.make_move(best_move[0], best_move[1])
                ai_turn_in_progress = False

            if game_board.game_over and not score_saved:
                winner_name = ""
                if game_board.winner == PLAYER_X: winner_name = p1_name
                elif game_board.winner == PLAYER_O: winner_name = p2_name
                save_score(winner_name, scores_data)
                score_saved = True

            game_board.draw(p1_name, p2_name, back_to_menu_button, ai_thinking=ai_turn_in_progress)

if __name__ == "__main__":
    main()