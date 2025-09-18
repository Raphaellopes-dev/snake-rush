################################################################################
#                                                                              #
#                          🐍 SNAKE RUSH — by Raphael Lopes                    #
#                                                                              #
#   Um jogo da cobrinha moderno, com efeitos visuais, sons e obstáculos        #
#   dinâmicos — construído com Pygame e Programação Orientada a Objetos.       #
#                                                                              #
#   Autor: Raphael Lopes                                                       #
#   LinkedIn: https://www.linkedin.com/in/raphael-lopes-4236a226a/             #
#   E-mail: Rapha1.dev@gmail.com                                               #
#   GitHub: https://github.com/Raphaellopes-dev                                #
#                                                                              #
#   💡 Inspirado na nostalgia dos fliperamas, com um toque moderno e visual.   #
#   🎮 Controles: Setas do teclado + clique no botão INICIAR                   #
#                                                                              #
################################################################################

import pygame
import random
import math
import sys
import time
import os

# Inicializa Pygame e Mixer de Som
pygame.init()
pygame.mixer.init()

# Configurações da tela
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
FPS = 60

# Cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN_HEAD = (0, 255, 100)
GREEN_BODY = (0, 200, 80)
RED = (255, 50, 50)
YELLOW = (255, 255, 0)
BLUE = (50, 150, 255)
OBSTACLE_COLOR = (255, 80, 80)
DARK_GREEN = (0, 150, 0)

# Fontes
pygame.font.init()
TITLE_FONT = pygame.font.SysFont("comicsansms", 64, bold=True)
SUBTITLE_FONT = pygame.font.SysFont("comicsansms", 28)
NORMAL_FONT = pygame.font.SysFont("arial", 26)
SMALL_FONT = pygame.font.SysFont("arial", 20)
SCORE_FONT = pygame.font.SysFont("arial", 32, bold=True)


# ==================== SONS (GERADOS POR CÓDIGO) ====================

class DummySound:
    """Classe dummy para fallback silencioso."""
    def play(self): pass

# Tenta criar sons com numpy. Se falhar, usa DummySound.
try:
    import numpy
    def create_sound(freq, duration=0.2, volume=0.3):
        sample_rate = 22050
        n_samples = int(round(duration * sample_rate))
        buf = numpy.zeros((n_samples, 2), dtype=numpy.int16)
        max_amplitude = 2 ** (16 - 1) - 1
        for s in range(n_samples):
            t = float(s) / sample_rate
            val = int(round(max_amplitude * math.sin(2.0 * math.pi * freq * t)))
            buf[s][0] = val
            buf[s][1] = val
        sound = pygame.sndarray.make_sound(buf)
        sound.set_volume(volume)
        return sound

    SOUND_EAT = create_sound(440, 0.1, 0.4)    # Nota A4 - comer
    SOUND_DEATH = create_sound(220, 0.5, 0.5)  # Nota A3 - morrer
    print("🎵 Sons ativados!")
except Exception as e:
    SOUND_EAT = DummySound()
    SOUND_DEATH = DummySound()
    print("⚠️  Numpy não encontrado. Sons desativados. (pip install numpy)")


# ==================== CLASSES DO JOGO ====================

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.life = 30
        self.size = random.randint(3, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.size = max(0, self.size - 0.1)

    def draw(self, screen):
        if self.life > 0:
            alpha = int(255 * (self.life / 30))
            surface = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(surface, (*self.color[:3], alpha), (int(self.size), int(self.size)), int(self.size))
            screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))

    def is_alive(self):
        return self.life > 0


class Food:
    def __init__(self):
        self.respawn()

    def respawn(self):
        self.x = random.randint(0, (SCREEN_WIDTH // GRID_SIZE) - 1) * GRID_SIZE
        self.y = random.randint(0, (SCREEN_HEIGHT // GRID_SIZE) - 1) * GRID_SIZE
        self.pulse_timer = 0
        self.size = GRID_SIZE - 4

    def update(self, delta_time):
        self.pulse_timer += delta_time * 5
        pulse_offset = math.sin(self.pulse_timer) * 3
        self.size = GRID_SIZE - 4 + pulse_offset

    def draw(self, screen):
        center_x = self.x + GRID_SIZE // 2
        center_y = self.y + GRID_SIZE // 2
        
        glow_radius = int(self.size * 1.5)
        glow_surface = pygame.Surface((glow_radius*2, glow_radius*2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (*RED[:3], 80), (glow_radius, glow_radius), glow_radius)
        screen.blit(glow_surface, (center_x - glow_radius, center_y - glow_radius))
        
        pygame.draw.circle(screen, RED, (center_x, center_y), int(self.size))
        pygame.draw.circle(screen, (255, 215, 0), (center_x, center_y), int(self.size * 0.6))


class Obstacle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.blink_timer = 0

    def respawn(self):
        """Muda posição aleatoriamente."""
        self.x = random.randint(0, (SCREEN_WIDTH // GRID_SIZE) - 1) * GRID_SIZE
        self.y = random.randint(0, (SCREEN_HEIGHT // GRID_SIZE) - 1) * GRID_SIZE

    def update(self, delta_time):
        self.blink_timer += delta_time

    def draw(self, screen):
        blink = 0.7 + 0.3 * math.sin(self.blink_timer * 4)
        blink = max(0.4, min(1.0, blink))
        r = int(OBSTACLE_COLOR[0] * blink)
        g = int(OBSTACLE_COLOR[1] * blink)
        b = int(OBSTACLE_COLOR[2] * blink)
        color = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
        pygame.draw.rect(screen, color, (self.x, self.y, GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, WHITE, (self.x, self.y, GRID_SIZE, GRID_SIZE), 2)


class Snake:
    def __init__(self):
        self.reset()

    def reset(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = (GRID_SIZE, 0)
        self.growing = False
        self.speed = 8
        self.counter = 0

    def get_head_position(self):
        return self.body[0]

    def change_direction(self, new_direction):
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction

    def move(self):
        self.counter += 1
        if self.counter < self.speed:
            return False

        self.counter = 0
        head_x, head_y = self.get_head_position()
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x, head_y + dir_y)

        # Game over se sair da tela ou bater em si mesmo
        if (new_head[0] < 0 or new_head[0] >= SCREEN_WIDTH or
            new_head[1] < 0 or new_head[1] >= SCREEN_HEIGHT or
            new_head in self.body):
            return True

        self.body.insert(0, new_head)
        if not self.growing:
            self.body.pop()
        else:
            self.growing = False

        return False

    def grow(self):
        self.growing = True

    def draw(self, screen):
        for i, segment in enumerate(self.body):
            x, y = segment
            if i == 0:
                color = GREEN_HEAD
                radius = GRID_SIZE // 2 + 2
            else:
                ratio = i / max(1, len(self.body) - 1)
                r = int(GREEN_HEAD[0] * (1 - ratio) + GREEN_BODY[0] * ratio)
                g = int(GREEN_HEAD[1] * (1 - ratio) + GREEN_BODY[1] * ratio)
                b = int(GREEN_HEAD[2] * (1 - ratio) + GREEN_BODY[2] * ratio)
                color = (r, g, b)
                radius = GRID_SIZE // 2

            pygame.draw.circle(screen, color, (x + GRID_SIZE//2, y + GRID_SIZE//2), int(radius))

            if i == 0:
                eye_offset = 3
                eye_size = 3
                dir_x, dir_y = self.direction
                if dir_x > 0:  # Direita
                    left_eye = (x + GRID_SIZE - eye_offset, y + GRID_SIZE//2 - eye_offset)
                    right_eye = (x + GRID_SIZE - eye_offset, y + GRID_SIZE//2 + eye_offset)
                elif dir_x < 0:  # Esquerda
                    left_eye = (x + eye_offset, y + GRID_SIZE//2 - eye_offset)
                    right_eye = (x + eye_offset, y + GRID_SIZE//2 + eye_offset)
                elif dir_y > 0:  # Baixo
                    left_eye = (x + GRID_SIZE//2 - eye_offset, y + GRID_SIZE - eye_offset)
                    right_eye = (x + GRID_SIZE//2 + eye_offset, y + GRID_SIZE - eye_offset)
                else:  # Cima
                    left_eye = (x + GRID_SIZE//2 - eye_offset, y + eye_offset)
                    right_eye = (x + GRID_SIZE//2 + eye_offset, y + eye_offset)
                pygame.draw.circle(screen, BLACK, left_eye, eye_size)
                pygame.draw.circle(screen, BLACK, right_eye, eye_size)


class GamePlay:
    def __init__(self, screen, player_name="Jogador"):
        self.screen = screen
        self.player_name = player_name
        self.score = 0
        self.state = "PLAYING"
        self.snake = Snake()
        self.food = Food()
        # Gera 5 obstáculos iniciais
        self.obstacles = [Obstacle(random.randint(0, (SCREEN_WIDTH//GRID_SIZE)-1) * GRID_SIZE,
                                 random.randint(0, (SCREEN_HEIGHT//GRID_SIZE)-1) * GRID_SIZE) for _ in range(5)]
        self.particles = []
        self.background_offset = 0
        self.game_over_timer = 0

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if self.state == "PLAYING":
                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0, -GRID_SIZE))
                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0, GRID_SIZE))
                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-GRID_SIZE, 0))
                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((GRID_SIZE, 0))
                elif self.state == "GAME_OVER":
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        self.reset()
                    elif event.key == pygame.K_ESCAPE:
                        return "BACK_TO_MENU"
        return None

    def update(self, delta_time):
        if self.state == "PLAYING":
            self.background_offset += 20 * delta_time
            if self.background_offset > SCREEN_HEIGHT:
                self.background_offset = 0

            self.food.update(delta_time)
            for obstacle in self.obstacles:
                obstacle.update(delta_time)

            if self.snake.move():
                SOUND_DEATH.play()
                self.state = "GAME_OVER"
                return

            head_x, head_y = self.snake.get_head_position()

            # Colisão com obstáculos
            for obstacle in self.obstacles:
                if (obstacle.x <= head_x < obstacle.x + GRID_SIZE and
                    obstacle.y <= head_y < obstacle.y + GRID_SIZE):
                    SOUND_DEATH.play()
                    self.state = "GAME_OVER"
                    return

            # Colisão com comida
            if (abs(head_x - self.food.x) < GRID_SIZE and abs(head_y - self.food.y) < GRID_SIZE):
                SOUND_EAT.play()
                self.snake.grow()
                self.score += 10
                # Partículas
                for _ in range(15):
                    self.particles.append(Particle(self.food.x + GRID_SIZE//2, self.food.y + GRID_SIZE//2, RED))
                # Obstáculos mudam de posição!
                for obstacle in self.obstacles:
                    obstacle.respawn()
                self.food.respawn()

            self.particles = [p for p in self.particles if p.is_alive()]
            for particle in self.particles:
                particle.update()

        elif self.state == "GAME_OVER":
            self.game_over_timer += delta_time

    def draw_background(self):
        for y in range(0, SCREEN_HEIGHT, 2):
            ratio = (y + self.background_offset) % SCREEN_HEIGHT / SCREEN_HEIGHT
            color_value = int(15 + 20 * math.sin(ratio * math.pi * 2 + self.background_offset * 0.01))
            color_value = max(0, min(240, color_value))
            color = (0, color_value, min(255, color_value + 15))
            pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))

    def draw(self):
        self.draw_background()
        for obstacle in self.obstacles:
            obstacle.draw(self.screen)
        self.food.draw(self.screen)
        for particle in self.particles:
            particle.draw(self.screen)
        self.snake.draw(self.screen)

        # Pontuação
        score_text = SCORE_FONT.render(f"{self.player_name}: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))

        # Game Over
        if self.state == "GAME_OVER":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            game_over_text = TITLE_FONT.render("GAME OVER", True, RED)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
            self.screen.blit(game_over_text, text_rect)

            final_score_text = SCORE_FONT.render(f"Pontuação: {self.score}", True, WHITE)
            self.screen.blit(final_score_text, final_score_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30)))

            restart_text = NORMAL_FONT.render("PRESSIONE ENTER PARA REINICIAR", True, GREEN_HEAD)
            menu_text = NORMAL_FONT.render("PRESSIONE ESC PARA VOLTAR", True, BLUE)
            self.screen.blit(restart_text, restart_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 100)))
            self.screen.blit(menu_text, menu_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 140)))

    def reset(self):
        self.score = 0
        self.state = "PLAYING"
        self.snake.reset()
        self.food.respawn()
        self.obstacles = [Obstacle(random.randint(0, (SCREEN_WIDTH//GRID_SIZE)-1) * GRID_SIZE,
                                 random.randint(0, (SCREEN_HEIGHT//GRID_SIZE)-1) * GRID_SIZE) for _ in range(5)]
        self.particles.clear()
        self.game_over_timer = 0


# ==================== LAUNCHER (TELA INICIAL MELHORADA) ====================

class Launcher:
    def __init__(self, screen):
        self.screen = screen
        self.player_name = "Jogador"  # Nome padrão
        self.input_active = False
        self.cursor_visible = True
        self.cursor_timer = 0
        self.title_pulse_timer = 0
        self.title_scale = 1.0
        
        # Elementos visuais — AJUSTADOS PARA MENOS ESPAÇAMENTO
        self.input_box = pygame.Rect(SCREEN_WIDTH//2 - 120, 300, 240, 45)
        self.start_button = pygame.Rect(SCREEN_WIDTH//2 - 80, 380, 160, 50)
        
        # Carrega imagem de fundo (cobra assustadora)
        self.background_image = None
        self.load_background_image()

    def load_background_image(self):
        """Tenta carregar a imagem da cobra. Se não encontrar, ignora."""
        possible_paths = [
            "snake_background.png",
            "assets/snake_background.png",
            "images/snake_background.png"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                try:
                    self.background_image = pygame.image.load(path).convert_alpha()
                    # Escala para caber na tela
                    self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))
                    print(f"✅ Imagem de fundo carregada: {path}")
                    return
                except Exception as e:
                    print(f"Erro ao carregar {path}: {e}")
                    continue
        print("⚠️  Imagem de fundo 'snake_background.png' não encontrada. Usando fundo preto.")

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.input_box.collidepoint(event.pos):
                    self.input_active = True
                else:
                    self.input_active = False
                
                if self.start_button.collidepoint(event.pos):
                    return "START_GAME"
                        
            if event.type == pygame.KEYDOWN and self.input_active:
                if event.key == pygame.K_BACKSPACE:
                    self.player_name = self.player_name[:-1]
                else:
                    if len(self.player_name) < 15:
                        self.player_name += event.unicode
        return None

    def update(self, delta_time):
        self.cursor_timer += delta_time
        if self.cursor_timer >= 0.5:
            self.cursor_visible = not self.cursor_visible
            self.cursor_timer = 0
        self.title_pulse_timer += delta_time
        self.title_scale = 0.97 + 0.08 * (math.sin(self.title_pulse_timer * 3) * 0.5 + 0.5)

    def draw(self):
        # Desenha fundo (imagem da cobra ou preto)
        if self.background_image:
            self.screen.blit(self.background_image, (0, 0))
            # Overlay escuro para melhorar legibilidade do texto
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))  # Escuro translúcido
            self.screen.blit(overlay, (0, 0))
        else:
            self.screen.fill(BLACK)

        # Título "Snake Rush"
        title_text = TITLE_FONT.render("Snake Rush", True, GREEN_HEAD)
        title_text_shadow = TITLE_FONT.render("Snake Rush", True, DARK_GREEN)
        
        scaled_width = int(title_text.get_width() * self.title_scale)
        scaled_height = int(title_text.get_height() * self.title_scale)
        
        if scaled_width > 0 and scaled_height > 0:
            scaled_title = pygame.transform.scale(title_text, (scaled_width, scaled_height))
            scaled_shadow = pygame.transform.scale(title_text_shadow, (scaled_width + 4, scaled_height + 4))
            
            # Posição AJUSTADA
            title_y = 180
            shadow_rect = scaled_shadow.get_rect(center=(SCREEN_WIDTH//2 + 2, title_y + 2))
            title_rect = scaled_title.get_rect(center=(SCREEN_WIDTH//2, title_y))
            
            self.screen.blit(scaled_shadow, shadow_rect)
            self.screen.blit(scaled_title, title_rect)
        
        # Créditos
        credits_text = SUBTITLE_FONT.render("Criado por Raphael Lopes", True, YELLOW)
        credits_rect = credits_text.get_rect(center=(SCREEN_WIDTH//2, 240))
        self.screen.blit(credits_text, credits_rect)
        
        # Instrução
        instruction_text = SMALL_FONT.render("Digite seu nome e clique em INICIAR", True, WHITE)
        instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH//2, 280))
        self.screen.blit(instruction_text, instruction_rect)
        
        # Caixa de texto — TEXTO CENTRALIZADO
        color = BLUE if self.input_active else WHITE
        pygame.draw.rect(self.screen, color, self.input_box, 3)
        pygame.draw.rect(self.screen, (30, 30, 50, 180), self.input_box.inflate(-4, -4))
        
        name_text = NORMAL_FONT.render(self.player_name, True, WHITE)
        # ✅ Centraliza o texto na caixa
        text_rect = name_text.get_rect(center=self.input_box.center)
        if name_text.get_width() > self.input_box.width - 20:
            text_surface = NORMAL_FONT.render("..." + self.player_name[-10:], True, WHITE)
            text_rect = text_surface.get_rect(center=self.input_box.center)
            self.screen.blit(text_surface, text_rect)
        else:
            self.screen.blit(name_text, text_rect)
        
        # Cursor piscando (ajustado para centralização)
        if self.input_active and self.cursor_visible:
            cursor_x = text_rect.right + 2
            cursor_y = self.input_box.y + 8
            pygame.draw.line(self.screen, WHITE, (cursor_x, cursor_y), 
                           (cursor_x, cursor_y + 28), 2)
        
        # Botão INICIAR
        mouse_pos = pygame.mouse.get_pos()
        button_color = GREEN_HEAD if self.start_button.collidepoint(mouse_pos) else DARK_GREEN
        
        # Brilho ao passar mouse
        if self.start_button.collidepoint(mouse_pos):
            glow_surface = pygame.Surface((self.start_button.width + 30, self.start_button.height + 30), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (*YELLOW, 60), glow_surface.get_rect(), border_radius=25)
            glow_rect = glow_surface.get_rect(center=self.start_button.center)
            self.screen.blit(glow_surface, glow_rect)
        
        pygame.draw.rect(self.screen, button_color, self.start_button, border_radius=20)
        pygame.draw.rect(self.screen, WHITE, self.start_button, 3, border_radius=20)
        
        start_text = SUBTITLE_FONT.render("INICIAR", True, WHITE)
        start_rect = start_text.get_rect(center=self.start_button.center)
        self.screen.blit(start_text, start_rect)

        # ✅ REMOVIDO: "PRESSIONE ESC PARA SAIR"


# ==================== CLASSE PRINCIPAL ====================

class SnakeRushGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Snake Rush")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "LAUNCHER"
        self.launcher = Launcher(self.screen)
        self.gameplay = None
        self.set_icon()

    def set_icon(self):
        try:
            icon = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(icon, GREEN_HEAD, (16, 16), 14)
            pygame.draw.circle(icon, BLACK, (12, 12), 3)
            pygame.draw.circle(icon, BLACK, (20, 12), 3)
            pygame.display.set_icon(icon)
        except: pass

    def run(self):
        last_time = time.time()
        while self.running:
            current_time = time.time()
            delta_time = current_time - last_time
            last_time = current_time

            if self.state == "LAUNCHER":
                result = self.launcher.handle_events()
                if result == "START_GAME":
                    self.gameplay = GamePlay(self.screen, self.launcher.player_name)
                    self.state = "GAME"
                    continue
            elif self.state == "GAME":
                result = self.gameplay.handle_events()
                if result == "BACK_TO_MENU":
                    self.state = "LAUNCHER"
                    continue

            self.screen.fill(BLACK)
            if self.state == "LAUNCHER":
                self.launcher.update(delta_time)
                self.launcher.draw()
            elif self.state == "GAME":
                self.gameplay.update(delta_time)
                self.gameplay.draw()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


# ==================== FUNÇÃO PRINCIPAL ====================

def main():
    print("🚀 Snake Rush — Versão Final com Alterações Solicitadas!")
    game = SnakeRushGame()
    game.run()


if __name__ == "__main__":
    main()