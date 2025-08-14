import pygame
import sys
import os
import math
import subprocess
import random
from pygame import mixer
from PIL import Image, ImageSequence

# Initialize Pygame
pygame.init()
mixer.init()

# Constants
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080
FPS = 144
CENTER_X = WINDOW_WIDTH // 2
CENTER_Y = WINDOW_HEIGHT // 2

# Colors (osu! inspired)
OSU_PINK = (255, 102, 171)
OSU_BLUE = (0, 202, 255)
OSU_PURPLE = (186, 85, 211)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BG = (16, 20, 24)
LIGHT_GRAY = (200, 200, 200)
TRANSPARENT = (0, 0, 0, 0)

class GifManager:
    def __init__(self):
        self.gifs = {}
        self.current_gif = None
        self.current_frames = []
        self.frame_index = 0
        self.last_frame_time = 0
        self.frame_duration = 41  # milliseconds per frame
        self.loading = False
        
    def load_gif(self, game_name, gif_path):
        """Load GIF frames from file"""
        if not os.path.exists(gif_path):
            print(f"GIF not found: {gif_path}")
            return False
            
        try:
            # Load GIF using PIL
            gif = Image.open(gif_path)
            frames = []
            
            for frame in ImageSequence.Iterator(gif):
                # Convert PIL image to pygame surface
                frame = frame.convert('RGBA')
                # Scale to fit screen while maintaining aspect ratio
                frame_width, frame_height = frame.size
                scale_x = WINDOW_WIDTH / frame_width
                scale_y = WINDOW_HEIGHT / frame_height
                scale = min(scale_x, scale_y)
                
                new_width = int(frame_width * scale)
                new_height = int(frame_height * scale)
                frame = frame.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Convert to pygame surface
                frame_str = frame.tobytes()
                pygame_surface = pygame.image.fromstring(frame_str, frame.size, 'RGBA')
                frames.append(pygame_surface)
            
            self.gifs[game_name] = frames
            print(f"Loaded {len(frames)} frames for {game_name}")
            return True
            
        except Exception as e:
            print(f"Error loading GIF {gif_path}: {e}")
            return False
    
    def set_current_gif(self, game_name):
        """Switch to a different GIF"""
        if game_name in self.gifs and self.current_gif != game_name:
            self.current_gif = game_name
            self.current_frames = self.gifs[game_name]
            self.frame_index = 0
            self.last_frame_time = pygame.time.get_ticks()
    
    def clear_current_gif(self):
        """Clear current GIF (show default background)"""
        self.current_gif = None
        self.current_frames = []
    
    def update(self):
        """Update animation frame"""
        if not self.current_frames:
            return
            
        current_time = pygame.time.get_ticks()
        if current_time - self.last_frame_time > self.frame_duration:
            self.frame_index = (self.frame_index + 1) % len(self.current_frames)
            self.last_frame_time = current_time
    
    def draw(self, screen):
        """Draw current GIF frame"""
        if not self.current_frames:
            return False
            
        current_frame = self.current_frames[self.frame_index]
        # Center the frame on screen
        frame_rect = current_frame.get_rect(center=(CENTER_X, CENTER_Y))
        
        # Create a semi-transparent overlay to darken the background
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))  # Semi-transparent black
        
        screen.blit(current_frame, frame_rect)
        screen.blit(overlay, (0, 0))
        return True
    
    def draw_center_only(self, screen):
        """Draw current GIF frame without overlay (for center title)"""
        if not self.current_frames:
            return False
            
        current_frame = self.current_frames[self.frame_index]
        # Center the frame on screen
        frame_rect = current_frame.get_rect(center=(CENTER_X, CENTER_Y))
        screen.blit(current_frame, frame_rect)
        return True

class CenterGifManager:
    def __init__(self):
        self.frames = []
        self.frame_index = 0
        self.last_frame_time = 0
        self.frame_duration = 41  # milliseconds per frame
        self.gif_width = 0
        self.gif_height = 0
        
    def load_gif(self, gif_path):
        """Load center title GIF"""
        if not os.path.exists(gif_path):
            print(f"Title GIF not found: {gif_path}")
            return False
            
        try:
            # Load GIF using PIL
            gif = Image.open(gif_path)
            frames = []
            
            for frame in ImageSequence.Iterator(gif):
                # Convert PIL image to pygame surface
                frame = frame.convert('RGBA')
                
                # Store original dimensions for positioning calculations
                if not self.gif_width:
                    self.gif_width, self.gif_height = frame.size
                
                # Convert to pygame surface
                frame_str = frame.tobytes()
                pygame_surface = pygame.image.fromstring(frame_str, frame.size, 'RGBA')
                frames.append(pygame_surface)
            
            self.frames = frames
            print(f"Loaded center title GIF with {len(frames)} frames ({self.gif_width}x{self.gif_height})")
            return True
            
        except Exception as e:
            print(f"Error loading center GIF {gif_path}: {e}")
            return False
    
    def update(self):
        """Update animation frame"""
        if not self.frames:
            return
            
        current_time = pygame.time.get_ticks()
        if current_time - self.last_frame_time > self.frame_duration:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.last_frame_time = current_time
    
    def draw(self, screen):
        """Draw center title GIF"""
        if not self.frames:
            return False
            
        current_frame = self.frames[self.frame_index]
        # Center the frame on screen
        frame_rect = current_frame.get_rect(center=(CENTER_X, CENTER_Y))
        screen.blit(current_frame, frame_rect)
        return True
    
    def get_bounds(self):
        """Get the bounding box of the center GIF for button positioning"""
        if not self.frames:
            return 0, 0
        
        # Return half-width and half-height for radius calculations
        return self.gif_width // 2, self.gif_height // 2

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.color = color
        self.life = random.uniform(60, 120)
        self.max_life = self.life
        self.size = random.uniform(2, 6)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vx *= 0.99
        self.vy *= 0.99
    
    def draw(self, screen):
        alpha = int((self.life / self.max_life) * 255)
        color_with_alpha = (*self.color, alpha)
        if alpha > 0:
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color_with_alpha, (self.size, self.size), self.size)
            screen.blit(surf, (self.x - self.size, self.y - self.size))
    
    def is_dead(self):
        return self.life <= 0

class GameButton:
    def __init__(self, name, path, description, color, angle, gif_id, center_gif_manager):
        self.name = name
        self.path = path
        self.description = description
        self.color = color
        self.gif_id = gif_id  # ID for corresponding GIF
        self.base_angle = angle
        self.current_angle = angle
        self.center_gif_manager = center_gif_manager
        self.size = 150
        self.hover_scale = 1.0
        self.target_scale = 1.0
        self.pulse = 0
        self.selected = False
        
        # Position will be calculated dynamically based on center GIF
        self.x = CENTER_X
        self.y = CENTER_Y
    
    def update(self, dt, mouse_pos, rotation_offset):
        # Update angle with global rotation
        self.current_angle = self.base_angle + rotation_offset
        
        # Calculate radius based on center GIF dimensions
        gif_half_width, gif_half_height = self.center_gif_manager.get_bounds()
        
        # Use the larger dimension and add some padding for button positioning
        base_radius = max(gif_half_width, gif_half_height) + 30
        
        # Update position around the center GIF
        self.x = CENTER_X + math.cos(self.current_angle) * base_radius
        self.y = CENTER_Y + math.sin(self.current_angle) * base_radius
        
        # Check hover
        distance = math.sqrt((mouse_pos[0] - self.x) ** 2 + (mouse_pos[1] - self.y) ** 2)
        self.target_scale = 1.3 if distance < self.size else 1.0
        
        # Smooth scaling
        self.hover_scale += (self.target_scale - self.hover_scale) * 0.1
        
        # Pulse animation when selected
        if self.selected:
            self.pulse += dt * 8
        else:
            self.pulse = 0
    
    def draw(self, screen, font):
        # Calculate final size with hover and pulse effects
        pulse_scale = 1 + math.sin(self.pulse) * 0.1 if self.selected else 0
        final_scale = self.hover_scale + pulse_scale
        final_size = self.size * final_scale
        
        # Draw outer glow
        glow_surf = pygame.Surface((final_size * 3, final_size * 3), pygame.SRCALPHA)
        glow_color = (*self.color, 30)
        pygame.draw.circle(glow_surf, glow_color, (final_size * 1.5, final_size * 1.5), final_size * 1.2)
        screen.blit(glow_surf, (self.x - final_size * 1.5, self.y - final_size * 1.5))
        
        # Draw main circle
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(final_size), 5)
        
        # Draw inner circle with transparency
        inner_surf = pygame.Surface((final_size * 2, final_size * 2), pygame.SRCALPHA)
        inner_color = (*self.color, 100)
        pygame.draw.circle(inner_surf, inner_color, (final_size, final_size), final_size - 5)
        screen.blit(inner_surf, (self.x - final_size, self.y - final_size))
        
        # Draw text
        text_surf = font.render(self.name, True, WHITE)
        text_rect = text_surf.get_rect(center=(int(self.x), int(self.y)))
        
        # Add text shadow
        shadow_surf = font.render(self.name, True, BLACK)
        shadow_rect = shadow_surf.get_rect(center=(int(self.x) + 2, int(self.y) + 2))
        screen.blit(shadow_surf, shadow_rect)
        screen.blit(text_surf, text_rect)
    
    def is_clicked(self, mouse_pos):
        distance = math.sqrt((mouse_pos[0] - self.x) ** 2 + (mouse_pos[1] - self.y) ** 2)
        return distance < self.size

class OsuGameHub:
    def __init__(self):
        # Set up display
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("CCTE GAME HUB")
        self.clock = pygame.time.Clock()
        
        # Initialize GIF managers
        self.gif_manager = GifManager()  # For background GIFs
        self.center_gif_manager = CenterGifManager()  # For center title GIF
        
        # Load center title GIF
        current_dir = os.path.dirname(os.path.abspath(__file__))
        title_gif_path = os.path.join(current_dir, "title.gif")
        self.center_gif_manager.load_gif(title_gif_path)
        
        # Fonts
        self.button_font = pygame.font.Font(None, 50)
        self.desc_font = pygame.font.Font(None, 32)
        self.small_font = pygame.font.Font(None, 24)
        
        total = 4
        gap = 2 * math.pi / total
        start_angle = 0  # or math.pi/4 for rotation

        self.buttons = []
        games = [
            ("Kuromi", "onegai-my-kuromi/game.py", "Magical adventure awaits!", OSU_PINK, "kuromi"),
            ("Casino", "pycasino/casino.py", "Feel the thrill of gambling!", OSU_BLUE, "casino"),
            ("Minigames", "pyzone/main.py", "Mini-games galore!", OSU_PURPLE, "minigames"),
            ("Super Mario", "pyzone/main.py", "Classic platformer action!", (255, 0, 0), "mario")
        ]

        # Load GIFs for each game
        gifs_folder = os.path.join(current_dir, "gifs")
        
        for i, (title, path, desc, color, gif_id) in enumerate(games):
            angle = start_angle + i * gap
            self.buttons.append(GameButton(title, path, desc, color, angle, gif_id, self.center_gif_manager))
            
            # Load corresponding GIF
            gif_path = os.path.join(gifs_folder, f"{i+1}.gif")
            self.gif_manager.load_gif(gif_id, gif_path)
        
        # Animation variables
        self.rotation = 0
        self.rotation_speed = 0.5
        self.particles = []
        self.selected_button = None
        self.fade_alpha = 0
        
        # Background elements
        self.bg_circles = []
        for _ in range(20):
            self.bg_circles.append({
                'x': random.randint(0, WINDOW_WIDTH),
                'y': random.randint(0, WINDOW_HEIGHT),
                'radius': random.randint(50, 200),
                'speed': random.uniform(0.5, 2),
                'color': random.choice([OSU_PINK, OSU_BLUE, OSU_PURPLE]),
                'alpha': random.randint(10, 30)
            })
    
    def create_particles(self, x, y, color, count=5):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
    
    def update_particles(self):
        self.particles = [p for p in self.particles if not p.is_dead()]
        for particle in self.particles:
            particle.update()
    
    def draw_background(self):
        # Try to draw GIF background first
        gif_drawn = self.gif_manager.draw(self.screen)
        
        if not gif_drawn:
            # Default background if no GIF is active
            self.screen.fill(DARK_BG)
            
            # Draw moving background circles
            for circle in self.bg_circles:
                circle['x'] += circle['speed']
                if circle['x'] > WINDOW_WIDTH + circle['radius']:
                    circle['x'] = -circle['radius']
                
                surf = pygame.Surface((circle['radius'] * 2, circle['radius'] * 2), pygame.SRCALPHA)
                color_with_alpha = (*circle['color'], circle['alpha'])
                pygame.draw.circle(surf, color_with_alpha, (circle['radius'], circle['radius']), circle['radius'])
                self.screen.blit(surf, (circle['x'] - circle['radius'], circle['y'] - circle['radius']))
    
    def draw_ui(self):
        # Instructions
        instructions = [
            "Click on a game to play!",
            "ESC to quit",
            f"FPS: {int(self.clock.get_fps())}"
        ]
        
        for i, instruction in enumerate(instructions):
            text_surf = self.small_font.render(instruction, True, LIGHT_GRAY)
            self.screen.blit(text_surf, (20, WINDOW_HEIGHT - 100 + i * 25))
        
        # Selected game description
        if self.selected_button:
            desc_surf = self.desc_font.render(self.selected_button.description, True, WHITE)
            desc_rect = desc_surf.get_rect(center=(CENTER_X, WINDOW_HEIGHT - 100))
            
            # Background for description
            bg_rect = pygame.Rect(desc_rect.x - 20, desc_rect.y - 10, desc_rect.width + 40, desc_rect.height + 20)
            surf = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
            surf.fill((*BLACK, 180))
            self.screen.blit(surf, bg_rect)
            
            self.screen.blit(desc_surf, desc_rect)
    
    def launch_game(self, game_path):
        """Launch a game subprocess"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            full_path = os.path.join(current_dir, game_path)
            
            if not os.path.exists(full_path):
                print(f"Game not found: {full_path}")
                return False
            
            game_dir = os.path.dirname(full_path)
            subprocess.Popen([sys.executable, full_path], cwd=game_dir)
            return True
            
        except Exception as e:
            print(f"Error launching game: {e}")
            return False
    
    def run(self):
        running = True
        dt = 0
        
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        for button in self.buttons:
                            if button.is_clicked(mouse_pos):
                                self.create_particles(button.x, button.y, button.color, 15)
                                self.launch_game(button.path)
                
                elif event.type == pygame.MOUSEMOTION:
                    # Update selected button based on hover
                    old_selected = self.selected_button
                    self.selected_button = None
                    
                    for button in self.buttons:
                        if button.is_clicked(mouse_pos):
                            self.selected_button = button
                            button.selected = True
                        else:
                            button.selected = False
                    
                    # Update GIF background based on selection
                    if self.selected_button and self.selected_button != old_selected:
                        self.gif_manager.set_current_gif(self.selected_button.gif_id)
            
            # Update rotation
            self.rotation += self.rotation_speed * dt
            
            # Update buttons
            for button in self.buttons:
                button.update(dt, mouse_pos, self.rotation)
            
            # Update particles
            self.update_particles()
            
            # Update GIF animations
            self.gif_manager.update()
            self.center_gif_manager.update()
            
            # Draw everything
            self.draw_background()
            
            # Draw particles
            for particle in self.particles:
                particle.draw(self.screen)
            
            # Draw center title GIF
            self.center_gif_manager.draw(self.screen)
            
            # Draw buttons
            for button in self.buttons:
                button.draw(self.screen, self.button_font)
            
            self.draw_ui()
            
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    hub = OsuGameHub()
    hub.run()