import pygame
import sys
import os
from connection import GeminiConnection

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gemini Translator Agent")

# Colors
BACKGROUND = (240, 245, 249)
PRIMARY = (75, 105, 255)
SECONDARY = (255, 105, 105)
ACCENT = (75, 200, 255)
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GRAY = (200, 200, 200)
LIGHT_GRAY = (230, 230, 230)

# Fonts
title_font = pygame.font.SysFont("Arial", 32, bold=True)
normal_font = pygame.font.SysFont("Arial", 20)
small_font = pygame.font.SysFont("Arial", 16)

# Languages
LANGUAGES = [
    "English", "Spanish", "French", "German", "Italian", "Portuguese",
    "Russian", "Chinese", "Japanese", "Korean", "Arabic", "Hindi"
]

class Button:
    def __init__(self, x, y, width, height, text, color=PRIMARY, hover_color=ACCENT):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        
    def draw(self, surface):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=10)
        
        text_surface = normal_font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def update(self, mouse_pos):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.is_hovered
        return False

class Dropdown:
    def __init__(self, x, y, width, height, options):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = options
        self.selected_option = options[0]
        self.is_active = False
        self.option_rects = []
        
        for i, option in enumerate(options):
            self.option_rects.append(pygame.Rect(x, y + height * (i + 1), width, height))
        
    def draw(self, surface):
        # Draw the main dropdown box
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=5)
        pygame.draw.rect(surface, PRIMARY, self.rect, 2, border_radius=5)
        
        text_surface = small_font.render(self.selected_option, True, BLACK)
        text_rect = text_surface.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        surface.blit(text_surface, text_rect)
        
        # Draw dropdown arrow
        pygame.draw.polygon(surface, PRIMARY, [
            (self.rect.right - 20, self.rect.centery - 5),
            (self.rect.right - 10, self.rect.centery - 5),
            (self.rect.right - 15, self.rect.centery + 5)
        ])
        
        # Draw options if active
        if self.is_active:
            for i, option in enumerate(self.options):
                pygame.draw.rect(surface, WHITE, self.option_rects[i], border_radius=5)
                pygame.draw.rect(surface, GRAY, self.option_rects[i], 1, border_radius=5)
                
                option_text = small_font.render(option, True, BLACK)
                option_rect = option_text.get_rect(midleft=(self.option_rects[i].x + 10, self.option_rects[i].centery))
                surface.blit(option_text, option_rect)
                
    def update(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.is_active = not self.is_active
            elif self.is_active:
                for i, rect in enumerate(self.option_rects):
                    if rect.collidepoint(event.pos):
                        self.selected_option = self.options[i]
                        self.is_active = False
                        return True
        
        return False

class TextBox:
    def __init__(self, x, y, width, height, placeholder="Enter text here..."):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = ""
        self.placeholder = placeholder
        self.is_active = False
        
    def draw(self, surface):
        # Draw the text box
        color = ACCENT if self.is_active else LIGHT_GRAY
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=10)
        pygame.draw.rect(surface, color, self.rect, 2, border_radius=10)
        
        # Draw text or placeholder
        if self.text:
            text_surface = normal_font.render(self.text, True, BLACK)
        else:
            text_surface = normal_font.render(self.placeholder, True, GRAY)
            
        # Create a padding for text
        text_rect = pygame.Rect(self.rect.x + 10, self.rect.y + 10, self.rect.width - 20, self.rect.height - 20)
        surface.blit(text_surface, text_rect)
        
    def update(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.is_active = self.rect.collidepoint(event.pos)
            
        if event.type == pygame.KEYDOWN and self.is_active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                return True
            else:
                # Limit text to 200 characters
                if len(self.text) < 200:
                    self.text += event.unicode
                    
        return False

def draw_header():
    """Draw the application header"""
    title = title_font.render("Gemini Translator Agent", True, PRIMARY)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 30))
    
    subtitle = small_font.render("Translate text between multiple languages using AI", True, BLACK)
    screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 70))

def main():
    # Create UI elements
    input_box = TextBox(50, 150, 700, 100, "Enter text to translate...")
    output_box = TextBox(50, 350, 700, 100, "Translation will appear here...")
    output_box.is_active = False  # Output box is not editable
    
    source_dropdown = Dropdown(50, 280, 200, 30, LANGUAGES)
    target_dropdown = Dropdown(550, 280, 200, 30, LANGUAGES)
    
    translate_button = Button(WIDTH // 2 - 60, 280, 120, 40, "Translate")
    
    # Create connection to Gemini API
    gemini_conn = GeminiConnection()
    
    # Status message
    status_message = ""
    status_color = PRIMARY
    
    # Main loop
    clock = pygame.time.Clock()
    running = True
    
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            input_box.update(event)
            if source_dropdown.update(event) or target_dropdown.update(event):
                pass
                
            if translate_button.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN and input_box.is_active):
                # Translate the text
                status_message = "Translating..."
                status_color = PRIMARY
                pygame.display.flip()  # Update the screen to show the status message
                
                translated_text = gemini_conn.translate_text(
                    input_box.text, 
                    source_dropdown.selected_option, 
                    target_dropdown.selected_option
                )
                output_box.text = translated_text
                status_message = "Translation complete!"
                status_color = PRIMARY
        
        # Update UI elements
        translate_button.update(mouse_pos)
        
        # Draw everything
        screen.fill(BACKGROUND)
        
        draw_header()
        
        # Draw labels
        input_label = normal_font.render("Text to translate:", True, BLACK)
        screen.blit(input_label, (50, 120))
        
        output_label = normal_font.render("Translated text:", True, BLACK)
        screen.blit(output_label, (50, 320))
        
        from_label = small_font.render("From:", True, BLACK)
        screen.blit(from_label, (50, 260))
        
        to_label = small_font.render("To:", True, BLACK)
        screen.blit(to_label, (550, 260))
        
        # Draw UI elements
        input_box.draw(screen)
        output_box.draw(screen)
        source_dropdown.draw(screen)
        target_dropdown.draw(screen)
        translate_button.draw(screen)
        
        # Draw status message
        if status_message:
            status_text = small_font.render(status_message, True, status_color)
            screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, 480))
        
        # Draw footer
        footer = small_font.render("Powered by Gemini AI", True, GRAY)
        screen.blit(footer, (WIDTH // 2 - footer.get_width() // 2, HEIGHT - 30))
        
        pygame.display.flip()
        clock.tick(30)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()