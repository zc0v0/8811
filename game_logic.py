from constants import BOARD_SIZE, EMPTY, X_PLAYER, O_PLAYER

class GameBoard:
    def __init__(self):
        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.history = []
    
    def reset(self):
        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.history = []
    
    def get_board(self):
        return self.board
    
    def set_board(self, board):
        self.board = [row.copy() for row in board]
    
    def make_move(self, row, col, player):
        if self.board[row][col] == EMPTY:
            self.history.append((row, col, player))
            self.board[row][col] = player
            return True
        return False
    
    def undo_move(self):
        if self.history:
            row, col, player = self.history.pop()
            self.board[row][col] = EMPTY
            return (row, col, player)
        return None
    
    def get_available_moves(self):
        moves = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] == EMPTY:
                    moves.append((row, col))
        return moves
    
    def is_full(self):
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] == EMPTY:
                    return False
        return True
    
    def check_winner(self):
        lines = []
        
        for row in range(BOARD_SIZE):
            lines.append([(row, col) for col in range(BOARD_SIZE)])
        
        for col in range(BOARD_SIZE):
            lines.append([(row, col) for row in range(BOARD_SIZE)])
        
        lines.append([(i, i) for i in range(BOARD_SIZE)])
        lines.append([(i, BOARD_SIZE - 1 - i) for i in range(BOARD_SIZE)])
        
        for line in lines:
            values = [self.board[row][col] for row, col in line]
            if all(v == X_PLAYER for v in values):
                return X_PLAYER, line
            if all(v == O_PLAYER for v in values):
                return O_PLAYER, line
        
        return None, None
    
    def is_game_over(self):
        winner, _ = self.check_winner()
        return winner is not None or self.is_full()
    
    def scan_lines(self):
        result = {
            'horizontal': [],
            'vertical': [],
            'diagonal': []
        }
        
        for row in range(BOARD_SIZE):
            line = []
            for col in range(BOARD_SIZE):
                line.append(self.board[row][col])
            result['horizontal'].append(line)
        
        for col in range(BOARD_SIZE):
            line = []
            for row in range(BOARD_SIZE):
                line.append(self.board[row][col])
            result['vertical'].append(line)
        
        diag1 = []
        diag2 = []
        for i in range(BOARD_SIZE):
            diag1.append(self.board[i][i])
            diag2.append(self.board[i][BOARD_SIZE - 1 - i])
        result['diagonal'].append(diag1)
        result['diagonal'].append(diag2)
        
        return result
