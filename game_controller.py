import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, X_PLAYER, O_PLAYER,
    EASY, MEDIUM, HARD, PVP, PVE
)
from game_logic import GameBoard
from ai import AIPlayer
from ui_renderer import UIRenderer

class GameController:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("井字棋游戏")
        self.clock = pygame.time.Clock()
        
        self.renderer = UIRenderer(self.screen)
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
    
    def reset_game(self):
        self.board.reset()
        self.current_player = X_PLAYER
        self.game_over = False
        self.winner = None
        self.winning_line = None
        self.waiting_for_ai = False
    
    def handle_player_move(self, row, col):
        if self.game_over or self.waiting_for_ai:
            return
        
        if self.board.make_move(row, col, self.current_player):
            self._check_game_state()
            
            if not self.game_over and self.game_mode == PVE:
                self.waiting_for_ai = True
    
    def ai_move(self):
        if self.game_over or self.ai_player is None:
            return
        
        move = self.ai_player.get_move(self.board, self.current_player)
        if move:
            row, col = move
            self.board.make_move(row, col, self.current_player)
            self._check_game_state()
        
        self.waiting_for_ai = False
    
    def _check_game_state(self):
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
    
    def draw_main_menu(self):
        self.renderer.fill_background()
        self.renderer.draw_text("井字棋游戏", WINDOW_WIDTH // 2, 100, font_size="large")
        
        mode_button = self.renderer.draw_button("选择游戏模式", WINDOW_WIDTH // 2, 220)
        exit_button = self.renderer.draw_button("退出游戏", WINDOW_WIDTH // 2, 320)
        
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
        self.renderer.fill_background()
        self.renderer.draw_text("选择游戏模式", WINDOW_WIDTH // 2, 100, font_size="large")
        
        pvp_button = self.renderer.draw_button("人人对战", WINDOW_WIDTH // 2, 200)
        pve_button = self.renderer.draw_button("人机对战", WINDOW_WIDTH // 2, 300)
        back_button = self.renderer.draw_button("返回", WINDOW_WIDTH // 2, 420)
        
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
        self.renderer.fill_background()
        self.renderer.draw_text("选择难度", WINDOW_WIDTH // 2, 100, font_size="large")
        
        easy_button = self.renderer.draw_button("简单", WINDOW_WIDTH // 2, 180)
        medium_button = self.renderer.draw_button("中等", WINDOW_WIDTH // 2, 280)
        hard_button = self.renderer.draw_button("困难", WINDOW_WIDTH // 2, 380)
        back_button = self.renderer.draw_button("返回", WINDOW_WIDTH // 2, 480)
        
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
        self.renderer.fill_background()
        
        mode_text = "人人对战" if self.game_mode == PVP else "人机对战"
        self.renderer.draw_text(f"模式: {mode_text}", WINDOW_WIDTH // 2, 35, font_size="small")
        
        if self.game_over:
            if self.winner == X_PLAYER:
                self.renderer.draw_text("X 获胜!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90, font_size="large")
            elif self.winner == O_PLAYER:
                self.renderer.draw_text("O 获胜!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90, font_size="large")
            else:
                self.renderer.draw_text("平局!", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90, font_size="large")
        else:
            if self.current_player == X_PLAYER:
                player_text = "X 的回合"
            else:
                player_text = "O 的回合"
            
            if self.waiting_for_ai:
                player_text += " (AI思考中...)"
            
            self.renderer.draw_text(player_text, WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90)
        
        self.renderer.draw_board(self.board.board, self.winning_line)
        
        undo_button = self.renderer.draw_small_button("悔棋", 90, WINDOW_HEIGHT - 35)
        reset_button = self.renderer.draw_small_button("重置", WINDOW_WIDTH // 2, WINDOW_HEIGHT - 35)
        menu_button = self.renderer.draw_small_button("菜单", WINDOW_WIDTH - 90, WINDOW_HEIGHT - 35)
        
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
                    pos = self.renderer.get_board_position(*event.pos)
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
