import pygame
import os
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, BOARD_SIZE, CELL_SIZE,
    BG_COLOR, LINE_COLOR, X_COLOR, O_COLOR, WIN_LINE_COLOR, TEXT_COLOR,
    BUTTON_COLOR, BUTTON_HOVER_COLOR, X_PLAYER, O_PLAYER, BOARD_PADDING
)

class UIRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.font_large = None
        self.font_normal = None
        self.font_small = None
        self._load_fonts()
    
    def _load_fonts(self):
        font_paths = [
            "C:/Windows/Fonts/simhei.ttf",
            "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simsun.ttc",
        ]
        
        selected_font = None
        for font_path in font_paths:
            if os.path.exists(font_path):
                selected_font = font_path
                break
        
        try:
            self.font_large = pygame.font.Font(selected_font, 48)
            self.font_normal = pygame.font.Font(selected_font, 32)
            self.font_small = pygame.font.Font(selected_font, 24)
        except:
            self.font_large = pygame.font.SysFont("simhei", 48)
            self.font_normal = pygame.font.SysFont("simhei", 32)
            self.font_small = pygame.font.SysFont("simhei", 24)
    
    def draw_text(self, text, x, y, color=TEXT_COLOR, font_size="normal"):
        if font_size == "large":
            font = self.font_large
        elif font_size == "small":
            font = self.font_small
        else:
            font = self.font_normal
        
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.center = (x, y)
        self.screen.blit(text_surface, text_rect)
        
        return text_rect
    
    def draw_button(self, text, x, y, min_width=180, height=50, color=BUTTON_COLOR, hover_color=BUTTON_HOVER_COLOR):
        mouse_pos = pygame.mouse.get_pos()
        
        text_surface = self.font_normal.render(text, True, TEXT_COLOR)
        text_width = text_surface.get_width()
        button_width = max(min_width, text_width + 40)
        
        button_rect = pygame.Rect(x - button_width//2, y - height//2, button_width, height)
        
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, hover_color, button_rect, border_radius=8)
        else:
            pygame.draw.rect(self.screen, color, button_rect, border_radius=8)
        
        pygame.draw.rect(self.screen, TEXT_COLOR, button_rect, 2, border_radius=8)
        
        text_rect = text_surface.get_rect(center=(x, y))
        self.screen.blit(text_surface, text_rect)
        
        return button_rect
    
    def draw_small_button(self, text, x, y, min_width=70, height=35, color=BUTTON_COLOR, hover_color=BUTTON_HOVER_COLOR):
        mouse_pos = pygame.mouse.get_pos()
        
        text_surface = self.font_small.render(text, True, TEXT_COLOR)
        text_width = text_surface.get_width()
        button_width = max(min_width, text_width + 20)
        
        button_rect = pygame.Rect(x - button_width//2, y - height//2, button_width, height)
        
        if button_rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, hover_color, button_rect, border_radius=5)
        else:
            pygame.draw.rect(self.screen, color, button_rect, border_radius=5)
        
        pygame.draw.rect(self.screen, TEXT_COLOR, button_rect, 1, border_radius=5)
        
        text_rect = text_surface.get_rect(center=(x, y))
        self.screen.blit(text_surface, text_rect)
        
        return button_rect
    
    def draw_board(self, board, winning_line=None):
        board_x = (WINDOW_WIDTH - CELL_SIZE * BOARD_SIZE) // 2
        board_y = BOARD_PADDING + 60
        
        board_rect = pygame.Rect(board_x, board_y, CELL_SIZE * BOARD_SIZE, CELL_SIZE * BOARD_SIZE)
        pygame.draw.rect(self.screen, (220, 220, 220), board_rect, border_radius=10)
        
        for i in range(1, BOARD_SIZE):
            pygame.draw.line(self.screen, LINE_COLOR,
                           (board_x + i * CELL_SIZE, board_y + 10),
                           (board_x + i * CELL_SIZE, board_y + CELL_SIZE * BOARD_SIZE - 10),
                           4)
            pygame.draw.line(self.screen, LINE_COLOR,
                           (board_x + 10, board_y + i * CELL_SIZE),
                           (board_x + CELL_SIZE * BOARD_SIZE - 10, board_y + i * CELL_SIZE),
                           4)
        
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                cell_value = board[row][col]
                center_x = board_x + col * CELL_SIZE + CELL_SIZE // 2
                center_y = board_y + row * CELL_SIZE + CELL_SIZE // 2
                
                if cell_value == X_PLAYER:
                    offset = 30
                    pygame.draw.line(self.screen, X_COLOR,
                                   (center_x - offset, center_y - offset),
                                   (center_x + offset, center_y + offset), 6)
                    pygame.draw.line(self.screen, X_COLOR,
                                   (center_x + offset, center_y - offset),
                                   (center_x - offset, center_y + offset), 6)
                elif cell_value == O_PLAYER:
                    pygame.draw.circle(self.screen, O_COLOR,
                                     (center_x, center_y), 30, 6)
        
        if winning_line:
            start_row, start_col = winning_line[0]
            end_row, end_col = winning_line[-1]
            
            start_x = board_x + start_col * CELL_SIZE + CELL_SIZE // 2
            start_y = board_y + start_row * CELL_SIZE + CELL_SIZE // 2
            end_x = board_x + end_col * CELL_SIZE + CELL_SIZE // 2
            end_y = board_y + end_row * CELL_SIZE + CELL_SIZE // 2
            
            pygame.draw.line(self.screen, WIN_LINE_COLOR,
                           (start_x, start_y), (end_x, end_y), 8)
    
    def get_board_position(self, mouse_x, mouse_y):
        board_x = (WINDOW_WIDTH - CELL_SIZE * BOARD_SIZE) // 2
        board_y = BOARD_PADDING + 60
        
        col = (mouse_x - board_x) // CELL_SIZE
        row = (mouse_y - board_y) // CELL_SIZE
        
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
            return row, col
        return None
    
    def fill_background(self):
        self.screen.fill(BG_COLOR)
