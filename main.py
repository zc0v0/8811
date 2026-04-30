import pygame
import sys
import os
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, BOARD_SIZE, CELL_SIZE, BOARD_PADDING,
    BG_COLOR, BOARD_COLOR, LINE_COLOR, X_COLOR, O_COLOR, WIN_LINE_COLOR, TEXT_COLOR,
    BUTTON_COLOR, BUTTON_HOVER_COLOR, X_PLAYER, O_PLAYER, EMPTY,
    EASY, MEDIUM, HARD, PVP, PVE
)
from game_logic import GameBoard
from ai import AIPlayer

def get_chinese_font(size):
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
        "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/msyhbd.ttc",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    try:
        return pygame.font.SysFont("microsoftyahei", size)
    except:
        pass
    
    try:
        return pygame.font.SysFont("simhei", size)
    except:
        pass
    
    return pygame.font.Font(None, size)

class TicTacToeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("井字棋游戏")
        self.clock = pygame.time.Clock()
        self.font = get_chinese_font(36)
        self.small_font = get_chinese_font(28)
        
        self.board = GameBoard()
        self.ai_player = None
        
        self.game_mode = None
        self.difficulty = MEDIUM
        self.current_player = X_PLAYER
        self.game_over = False
        self.winner = None
        self.winning_line = None
        self.waiting_for_ai = False
        
        self.menu_state = "main"
        
    def draw_text(self, text, x, y, color=TEXT_COLOR, font=None):
        if font is None:
            font = self.font
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.center = (x, y)
        self.screen.blit(text_surface, text_rect)
    
    def draw_button(self, text, x, y, width, height, color=BUTTON_COLOR, hover_color=BUTTON_HOVER_COLOR):
        mouse_pos = pygame.mouse.get_pos()
        button_rect = pygame.Rect(x - width//2, y - height//2, width, height)
        
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, hover_color, button_rect)
        else:
            pygame.draw.rect(self.screen, color, button_rect)
        
        pygame.draw.rect(self.screen, TEXT_COLOR, button_rect, 2)
        self.draw_text(text, x, y)
        
        return button_rect
    
    def draw_board(self):
        board_x = (WINDOW_WIDTH - CELL_SIZE * BOARD_SIZE) // 2
        board_y = BOARD_PADDING + 50
        
        for row in range(BOARD_SIZE + 1):
            pygame.draw.line(self.screen, LINE_COLOR,
                           (board_x, board_y + row * CELL_SIZE),
                           (board_x + BOARD_SIZE * CELL_SIZE, board_y + row * CELL_SIZE),
                           3)
        
        for col in range(BOARD_SIZE + 1):
            pygame.draw.line(self.screen, LINE_COLOR,
                           (board_x + col * CELL_SIZE, board_y),
                           (board_x + col * CELL_SIZE, board_y + BOARD_SIZE * CELL_SIZE),
                           3)
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                cell_value = self.board.board[row][col]
                center_x = board_x + col * CELL_SIZE + CELL_SIZE // 2
                center_y = board_y + row * CELL_SIZE + CELL_SIZE // 2
                
                if cell_value == X_PLAYER:
                    pygame.draw.line(self.screen, X_COLOR,
                                   (center_x - 30, center_y - 30),
                                   (center_x + 30, center_y + 30), 4)
                    pygame.draw.line(self.screen, X_COLOR,
                                   (center_x + 30, center_y - 30),
                                   (center_x - 30, center_y + 30), 4)
                elif cell_value == O_PLAYER:
                    pygame.draw.circle(self.screen, O_COLOR,
                                     (center_x, center_y), 30, 4)
        
        if self.winning_line:
            start_row, start_col = self.winning_line[0]
            end_row, end_col = self.winning_line[-1]
            
            start_x = board_x + start_col * CELL_SIZE + CELL_SIZE // 2
            start_y = board_y + start_row * CELL_SIZE + CELL_SIZE // 2
            end_x = board_x + end_col * CELL_SIZE + CELL_SIZE // 2
            end_y = board_y + end_row * CELL_SIZE + CELL_SIZE // 2
            
            pygame.draw.line(self.screen, WIN_LINE_COLOR,
                           (start_x, start_y), (end_x, end_y), 5)
    
    def get_board_position(self, mouse_x, mouse_y):
        board_x = (WINDOW_WIDTH - CELL_SIZE * BOARD_SIZE) // 2
        board_y = BOARD_PADDING + 50
        
        col = (mouse_x - board_x) // CELL_SIZE
        row = (mouse_y - board_y) // CELL_SIZE
        
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col
        return None
    
    def handle_player_move(self, row, col):
        if self.game_over or self.waiting_for_ai:
            return
        
        if self.board.make_move(row, col, self.current_player):
            self.check_game_state()
            
            if not self.game_over and self.game_mode == PVE:
                self.waiting_for_ai = True
    
    def ai_move(self):
        if self.game_over or self.ai_player is None:
            return
        
        move = self.ai_player.get_move(self.board, self.current_player)
        if move:
            row, col = move
            self.board.make_move(row, col, self.current_player)
            self.check_game_state()
        
        self.waiting_for_ai = False
    
    def check_game_state(self):
        winner, winning_line = self.board.check_winner()
        if winner:
            self.winner = winner
            self.winning_line = winning_line
            self.game_over = True
        elif self.board.is_full():
            self.game_over = True
        else:
            self.current_player = O_PLAYER if self.current_player == X_PLAYER else X_PLAYER
    
    def undo_move(self):
        if self.game_mode == PVP:
            move = self.board.undo_move()
            if move:
                self.current_player = O_PLAYER if self.current_player == X_PLAYER else X_PLAYER
                self.game_over = False
                self.winner = None
                self.winning_line = None
        else:
            for _ in range(2):
                move = self.board.undo_move()
                if move:
                    self.game_over = False
                    self.winner = None
                    self.winning_line = None
    
    def reset_game(self):
        self.board.reset()
        self.current_player = X_PLAYER
        self.game_over = False
        self.winner = None
        self.winning_line = None
        self.waiting_for_ai = False
    
    def draw_main_menu(self):
        self.screen.fill(BG_COLOR)
        self.draw_text("井字棋游戏", WINDOW_WIDTH // 2, 80)
        
        mode_button = self.draw_button("选择游戏模式", WINDOW_WIDTH // 2, 200, 200, 50)
        exit_button = self.draw_button("退出游戏", WINDOW_WIDTH // 2, 300, 200, 50)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if mode_button.collidepoint(event.pos):
                    self.menu_state = "mode"
                elif exit_button.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()
    
    def draw_mode_menu(self):
        self.screen.fill(BG_COLOR)
        self.draw_text("选择游戏模式", WINDOW_WIDTH // 2, 80)
        
        pvp_button = self.draw_button("人人对战 (PVP)", WINDOW_WIDTH // 2, 180, 200, 50)
        pve_button = self.draw_button("人机对战 (PVE)", WINDOW_WIDTH // 2, 280, 200, 50)
        back_button = self.draw_button("返回", WINDOW_WIDTH // 2, 380, 200, 50)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if pvp_button.collidepoint(event.pos):
                    self.game_mode = PVP
                    self.ai_player = None
                    self.reset_game()
                    self.menu_state = "game"
                elif pve_button.collidepoint(event.pos):
                    self.game_mode = PVE
                    self.menu_state = "difficulty"
                elif back_button.collidepoint(event.pos):
                    self.menu_state = "main"
    
    def draw_difficulty_menu(self):
        self.screen.fill(BG_COLOR)
        self.draw_text("选择难度", WINDOW_WIDTH // 2, 80)
        
        easy_button = self.draw_button("简单", WINDOW_WIDTH // 2, 180, 200, 50)
        medium_button = self.draw_button("中等", WINDOW_WIDTH // 2, 280, 200, 50)
        hard_button = self.draw_button("困难", WINDOW_WIDTH // 2, 380, 200, 50)
        back_button = self.draw_button("返回", WINDOW_WIDTH // 2, 450, 200, 40)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if easy_button.collidepoint(event.pos):
                    self.difficulty = EASY
                    self.ai_player = AIPlayer(EASY)
                    self.reset_game()
                    self.menu_state = "game"
                elif medium_button.collidepoint(event.pos):
                    self.difficulty = MEDIUM
                    self.ai_player = AIPlayer(MEDIUM)
                    self.reset_game()
                    self.menu_state = "game"
                elif hard_button.collidepoint(event.pos):
                    self.difficulty = HARD
                    self.ai_player = AIPlayer(HARD)
                    self.reset_game()
                    self.menu_state = "game"
                elif back_button.collidepoint(event.pos):
                    self.menu_state = "mode"
    
    def draw_game_screen(self):
        self.screen.fill(BG_COLOR)
        
        mode_text = "人人对战" if self.game_mode == PVP else "人机对战"
        self.draw_text(f"模式: {mode_text}", WINDOW_WIDTH // 2, 30, font=self.small_font)
        
        if self.game_over:
            if self.winner == X_PLAYER:
                self.draw_text("X 获胜!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80)
            elif self.winner == O_PLAYER:
                self.draw_text("O 获胜!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80)
            else:
                self.draw_text("平局!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80)
        else:
            if self.current_player == X_PLAYER:
                player_text = "X 的回合"
            else:
                player_text = "O 的回合"
            
            if self.waiting_for_ai:
                player_text += " (AI思考中...)"
            
            self.draw_text(player_text, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 80)
        
        self.draw_board()
        
        undo_button = self.draw_button("悔棋", 80, WINDOW_HEIGHT - 30, 80, 35)
        reset_button = self.draw_button("重置", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 30, 80, 35)
        menu_button = self.draw_button("菜单", WINDOW_WIDTH - 80, WINDOW_HEIGHT - 30, 80, 35)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if undo_button.collidepoint(event.pos):
                    self.undo_move()
                elif reset_button.collidepoint(event.pos):
                    self.reset_game()
                elif menu_button.collidepoint(event.pos):
                    self.menu_state = "main"
                else:
                    pos = self.get_board_position(*event.pos)
                    if pos and not self.waiting_for_ai:
                        self.handle_player_move(*pos)
    
    def run(self):
        while True:
            if self.menu_state == "main":
                self.draw_main_menu()
            elif self.menu_state == "mode":
                self.draw_mode_menu()
            elif self.menu_state == "difficulty":
                self.draw_difficulty_menu()
            elif self.menu_state == "game":
                if self.waiting_for_ai and not self.game_over:
                    pygame.time.delay(500)
                    self.ai_move()
                self.draw_game_screen()
            
            pygame.display.flip()
            self.clock.tick(30)

if __name__ == "__main__":
    game = TicTacToeGame()
    game.run()
