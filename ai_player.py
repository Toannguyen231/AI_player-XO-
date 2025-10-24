import math
import random
import copy

BOARD_SIZE = 15
EMPTY = 0
PLAYER_X = 1
PLAYER_O = 2


class AIPlayer:
    def __init__(self, player_id, depth=3):
        self.player_id = player_id
        self.opponent_id = PLAYER_X if player_id == PLAYER_O else PLAYER_O
        self.depth = depth

    # --- TÌM NƯỚC ĐI TỐT NHẤT ---
    def find_best_move(self, board_state):
        best_score = -math.inf
        best_move = None
        possible_moves = self.get_possible_moves_efficient(board_state.board)

        if not possible_moves:
            return (BOARD_SIZE // 2, BOARD_SIZE // 2)

        random.shuffle(possible_moves)

        for move_row, move_col in possible_moves:
            temp_board = copy.deepcopy(board_state.board)
            temp_board[move_row][move_col] = self.player_id
            score = self.minimax(temp_board, self.depth - 1, False, -math.inf, math.inf)
            if score > best_score:
                best_score = score
                best_move = (move_row, move_col)
        return best_move

    # --- MINIMAX CẢI TIẾN ---
    def minimax(self, current_board, depth, is_maximizing, alpha, beta):
        winner = self._get_winner_from_board(current_board)
        if winner == self.player_id:
            return 1_000_000 + depth
        if winner == self.opponent_id:
            return -1_000_000 - depth
        if self._is_board_full(current_board):
            return 0
        if depth == 0:
            return self.evaluate_board(current_board)

        possible_moves = self.get_possible_moves_efficient(current_board)

        if is_maximizing:
            max_eval = -math.inf
            for r, c in possible_moves:
                temp_board = copy.deepcopy(current_board)
                temp_board[r][c] = self.player_id
                eval = self.minimax(temp_board, depth - 1, False, alpha, beta)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = math.inf
            for r, c in possible_moves:
                temp_board = copy.deepcopy(current_board)
                temp_board[r][c] = self.opponent_id
                eval = self.minimax(temp_board, depth - 1, True, alpha, beta)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    # --- TỐI ƯU TÌM NƯỚC HỢP LÝ ---
    def get_possible_moves_efficient(self, board_matrix):
        moves = set()
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board_matrix[r][c] != EMPTY:
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            if dr == 0 and dc == 0:
                                continue
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and board_matrix[nr][nc] == EMPTY:
                                moves.add((nr, nc))
        if not moves and self._is_board_empty(board_matrix):
            return [(BOARD_SIZE // 2, BOARD_SIZE // 2)]
        return list(moves)

    # --- TRẠNG THÁI BÀN CỜ ---
    def _is_board_full(self, board_matrix):
        return all(cell != EMPTY for row in board_matrix for cell in row)

    def _is_board_empty(self, board_matrix):
        return all(cell == EMPTY for row in board_matrix for cell in row)

    def _get_winner_from_board(self, board_matrix):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                player = board_matrix[r][c]
                if player == EMPTY:
                    continue
                for dr, dc in [(1, 0), (0, 1), (1, 1), (1, -1)]:
                    count = 0
                    for i in range(5):
                        nr, nc = r + i * dr, c + i * dc
                        if not (0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE):
                            break
                        if board_matrix[nr][nc] != player:
                            break
                        count += 1
                    if count == 5:
                        return player
        return EMPTY

    # --- HÀM ĐÁNH GIÁ THÔNG MINH ---
    def evaluate_board(self, board_matrix):
        total_score = 0
        lines = []

        # Hàng ngang, dọc
        lines.extend(board_matrix)
        lines.extend(zip(*board_matrix))

        # Chéo chính
        for d in range(-BOARD_SIZE + 1, BOARD_SIZE):
            diag = [board_matrix[i][i - d] for i in range(max(d, 0), min(BOARD_SIZE, BOARD_SIZE + d))]
            lines.append(diag)

        # Chéo phụ
        for d in range(2 * BOARD_SIZE - 1):
            diag = []
            for r in range(BOARD_SIZE):
                c = d - r
                if 0 <= c < BOARD_SIZE:
                    diag.append(board_matrix[r][c])
            lines.append(diag)

        for line in lines:
            total_score += self.evaluate_line(line)

        return total_score

    # --- ĐÁNH GIÁ TỪNG HÀNG ---
    def evaluate_line(self, line):
        score = 0
        for i in range(len(line) - 4):
            window = line[i:i + 5]
            score += self.pattern_score(window)
        return score

    # --- PHÂN TÍCH MẪU 5 Ô ---
    def pattern_score(self, window):
        count_self = window.count(self.player_id)
        count_opp = window.count(self.opponent_id)
        count_empty = window.count(EMPTY)

        if count_self > 0 and count_opp > 0:
            return 0  # Bị chặn hai bên, vô dụng

        # --- TẤN CÔNG ---
        if count_opp == 0:
            if count_self == 5:
                return 100000
            elif count_self == 4 and count_empty == 1:
                return 10000
            elif count_self == 3 and count_empty == 2:
                return 1000
            elif count_self == 2 and count_empty == 3:
                return 100
            elif count_self == 1 and count_empty == 4:
                return 10

        # --- PHÒNG THỦ ---
        if count_self == 0:
            if count_opp == 5:
                return -100000
            elif count_opp == 4 and count_empty == 1:
                return -12000  # Phòng thủ cao hơn tấn công
            elif count_opp == 3 and count_empty == 2:
                return -1500
            elif count_opp == 2 and count_empty == 3:
                return -120
            elif count_opp == 1 and count_empty == 4:
                return -15

        return 0