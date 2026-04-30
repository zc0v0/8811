import random
from constants import BOARD_SIZE, EMPTY, X_PLAYER, O_PLAYER, EASY, MEDIUM, HARD, SCORE_WIN, SCORE_DRAW, SCORE_LOSE
from game_logic import GameBoard

class AIPlayer:
    def __init__(self, difficulty=MEDIUM):
        self.difficulty = difficulty
    
    def get_move(self, board: GameBoard, player: int) -> tuple:
        available_moves = board.get_available_moves()
        
        if not available_moves:
            return None
        
        if self.difficulty == EASY:
            return random.choice(available_moves)
        elif self.difficulty == MEDIUM:
            return self._medium_strategy(board, player)
        else:
            return self._minimax_strategy(board, player)
    
    def _medium_strategy(self, board: GameBoard, player: int) -> tuple:
        available_moves = board.get_available_moves()
        
        if random.random() < 0.3:
            return random.choice(available_moves)
        
        for row, col in available_moves:
            board.make_move(row, col, player)
            winner, _ = board.check_winner()
            board.undo_move()
            if winner == player:
                return (row, col)
        
        opponent = O_PLAYER if player == X_PLAYER else X_PLAYER
        for row, col in available_moves:
            board.make_move(row, col, opponent)
            winner, _ = board.check_winner()
            board.undo_move()
            if winner == opponent:
                return (row, col)
        
        center = (BOARD_SIZE // 2, BOARD_SIZE // 2)
        if center in available_moves:
            return center
        
        corners = [(0, 0), (0, BOARD_SIZE - 1), (BOARD_SIZE - 1, 0), (BOARD_SIZE - 1, BOARD_SIZE - 1)]
        available_corners = [c for c in corners if c in available_moves]
        if available_corners:
            return random.choice(available_corners)
        
        return random.choice(available_moves)
    
    def _minimax_strategy(self, board: GameBoard, player: int) -> tuple:
        best_score = float('-inf')
        best_move = None
        available_moves = board.get_available_moves()
        
        for row, col in available_moves:
            board.make_move(row, col, player)
            score = self._minimax(board, 0, False, player)
            board.undo_move()
            
            if score > best_score:
                best_score = score
                best_move = (row, col)
        
        return best_move
    
    def _minimax(self, board: GameBoard, depth: int, is_maximizing: bool, ai_player: int) -> int:
        winner, _ = board.check_winner()
        
        if winner == ai_player:
            return SCORE_WIN - depth
        elif winner is not None:
            return SCORE_LOSE + depth
        elif board.is_full():
            return SCORE_DRAW
        
        if is_maximizing:
            best_score = float('-inf')
            for row, col in board.get_available_moves():
                board.make_move(row, col, ai_player)
                score = self._minimax(board, depth + 1, False, ai_player)
                board.undo_move()
                best_score = max(score, best_score)
            return best_score
        else:
            opponent = O_PLAYER if ai_player == X_PLAYER else X_PLAYER
            best_score = float('inf')
            for row, col in board.get_available_moves():
                board.make_move(row, col, opponent)
                score = self._minimax(board, depth + 1, True, ai_player)
                board.undo_move()
                best_score = min(score, best_score)
            return best_score
