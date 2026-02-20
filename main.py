import pgzrun
from pygame import Rect

WIDTH = 800
HEIGHT = 600
TITLE = "Platforms"

state = "MENU"
audio_enabled = True

class Button:
    def __init__(self, image_name, pos):
        self.actor = Actor(image_name, pos)
        
    def draw(self):
        self.actor.draw()
        
    def is_clicked(self, pos):
        return self.actor.collidepoint(pos)

class Entity:
    def __init__(self, x, y, idle_frames, run_frames):
        self.actor = Actor(idle_frames[0], (x, y))
        self.idle_frames = idle_frames
        self.run_frames = run_frames
        self.frame_index = 0
        self.frame_timer = 0
        self.is_running = False
        self.dx = 0
        self.dy = 0
        self.speed = 5
        self.gravity = 0.4
        self.jumping = False

    def draw(self):
        self.actor.draw()

    def animate(self, dt):
        self.frame_timer += dt
        if self.frame_timer > 0.2:
            self.frame_timer = 0
            self.frame_index = (self.frame_index + 1) % 2
            
            if self.is_running:
                self.actor.image = self.run_frames[self.frame_index]
            else:
                self.actor.image = self.idle_frames[self.frame_index]

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, ["player_idle_1", "player_idle_2"], ["player_run_1", "player_run_2"])
        
    def update(self, dt, platforms):
        self.is_running = False
        self.dx = 0
        
        if keyboard.left:
            self.dx = -self.speed
            self.is_running = True
        elif keyboard.right:
            self.dx = self.speed
            self.is_running = True
            
        if keyboard.up and not self.jumping:
            self.dy = -11
            self.jumping = True
            if audio_enabled:
                sounds.jump.play()
                
        self.dy += self.gravity
        
        nearby_platforms = [p for p in platforms if abs(p.x - self.actor.x) < 100]
        
        self.actor.x += self.dx
        for p in nearby_platforms:
            if p.colliderect(self.actor):
                if getattr(p, 'is_finish_line', False):
                    return "VICTORY"
                if self.dx > 0:
                    self.actor.right = p.left
                elif self.dx < 0:
                    self.actor.left = p.right
                    
        self.actor.y += self.dy
        for p in nearby_platforms:
            if p.colliderect(self.actor):
                if getattr(p, 'is_finish_line', False):
                    return "VICTORY"
                if self.dy > 0:
                    self.actor.bottom = p.top
                    self.dy = 0
                    self.jumping = False
                elif self.dy < 0:
                    self.actor.top = p.bottom
                    self.dy = 0

        if self.actor.x > 400:
            shift = self.actor.x - 400
            self.actor.x = 400
            for p in platforms: p.x -= shift
            for e in enemies:
                e.actor.x -= shift
        elif self.actor.x < 100:
            shift = 100 - self.actor.x
            self.actor.x = 100
            for p in platforms: p.x += shift
            for e in enemies:
                e.actor.x += shift

        if self.actor.bottom > HEIGHT + 100:
            return "GAME_OVER"
            
        self.animate(dt)
        return "PLAYING"

class Enemy(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, ["enemy_idle_1", "enemy_idle_2"], ["enemy_run_1", "enemy_run_2"])
        self.dx = -2
        self.is_running = True
        self.active = False
        
    def update(self, dt, platforms):
        if not self.active:
            if self.actor.x < WIDTH + 50:
                self.active = True
            else:
                return
                
        nearby_platforms = [p for p in platforms if abs(p.x - self.actor.x) < 100]
        
        self.dy += self.gravity
        self.actor.x += self.dx
        for p in nearby_platforms:
            if self.actor.colliderect(p):
                if self.dx > 0:
                    self.actor.right = p.left
                    self.dx *= -1
                elif self.dx < 0:
                    self.actor.left = p.right
                    self.dx *= -1
                    
        self.actor.y += self.dy
        for p in nearby_platforms:
            if self.actor.colliderect(p):
                if self.dy > 0:
                    self.actor.bottom = p.top
                    self.dy = 0
                elif self.dy < 0:
                    self.actor.top = p.bottom
                    self.dy = 0
                    
        self.animate(dt)

btn_start = Button("btn_start", (WIDTH//2, 200))
btn_audio = Button("btn_audio", (WIDTH//2, 300))
btn_exit = Button("btn_exit", (WIDTH//2, 400))

player = None
enemies = []
platforms = []

def build_level():
    global player, enemies, platforms
    player = Player(100, 300)
    platforms = []
    enemies = []
    level = [
        "                                                                                                                                                                                                                      ",
        "                                                                                                                                                                                                                      ",
        "                                                                                                                                                                                                                      ",
        "                                                    ?                                                                                                                                                                 ",
        "                                                                                                                                                                                                                      ",
        "                                                                                                                                                                                                                      ",
        "                 ?   ?                B                                                                                                                                                               C         ",
        "                                      B                                                     B              BB       BB                BB          BB                            BB   BB                       C         ",
        "          ? B?B ?                     B                              ?                      B              BB       BB                BB          BB                           BBB   BBB                      C         ",
        "                                      B                              B                      B              BB   E   BB                BB          BB                          BBBB   BBBB                    CC         ",
        "                                     BB                              B                      B              BB       BB                BB   E      BB                         BBBBB   BBBBB  B               CCC         ",
        "                                    BBB           EE                 B               EE     B    E  E      BB       BB      EE        BB          BB       EE               BBBBBB   BBBBBB               CCCCC         ",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG",
        "GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG   GGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGGG"
    ]
    
    y = HEIGHT - (len(level) * 32)
    for row in level:
        x = 0
        for col in row:
            if col in ['G', 'B', '?', 'C']:
                p_actor = Actor("tile", (x + 16, y + 16))
                if col == 'C':
                    p_actor.is_finish_line = True
                platforms.append(p_actor)
            elif col == 'E':
                enemies.append(Enemy(x + 16, y + 16))
            x += 32
        y += 32
    
    if audio_enabled:
        sounds.bg_music.play(-1)

def check_enemy_collisions():
    for enemy in enemies:
        p_rect = Rect(int(player.actor.left + 8), int(player.actor.top + 8), int(player.actor.width - 16), int(player.actor.height - 16))
        e_rect = Rect(int(enemy.actor.left + 8), int(enemy.actor.top + 8), int(enemy.actor.width - 16), int(enemy.actor.height - 16))
        
        if p_rect.colliderect(e_rect):
            if player.dy > 0 and player.actor.bottom < enemy.actor.centery + 15:
                enemies.remove(enemy)
                player.dy = -12.5
                if audio_enabled: sounds.jump.play()
                return False
            else:
                if audio_enabled: sounds.hit.play()
                return True
    return False

def draw():
    screen.clear()
    screen.blit("bg", (0,0))
    
    if state == "MENU":
        screen.draw.text("Aventura de Plataforma", center=(WIDTH//2, 100), fontsize=60, color="black")
        btn_start.draw()
        btn_audio.draw()
        btn_exit.draw()
        
    elif state == "PLAYING":
        for p in platforms:
            if -32 < p.x < WIDTH + 32:
                p.draw()
        for e in enemies:
            if -32 < e.actor.x < WIDTH + 32:
                e.draw()
        player.draw()
        screen.draw.text("Mova com SETAS. Pule com CIMA", topleft=(10, 10), fontsize=30, color="black")
        
    elif state == "GAME_OVER":
        screen.draw.text("FIM DE JOGO!", center=(WIDTH//2, 250), fontsize=80, color="red")
        screen.draw.text("Clique para tentar novamente", center=(WIDTH//2, 350), fontsize=40, color="black")
        
    elif state == "VICTORY":
        screen.draw.text("VOCÊ VENCEU!", center=(WIDTH//2, 250), fontsize=80, color="green")
        screen.draw.text("Clique para jogar novamente", center=(WIDTH//2, 350), fontsize=40, color="black")

def update(dt):
    global state
    if state == "PLAYING":
        state = player.update(dt, platforms)
        if state in ["GAME_OVER", "VICTORY"]:
            sounds.bg_music.stop()
            
        if state == "PLAYING":
            for e in enemies[:]:
                e.update(dt, platforms)
                if e.actor.top > HEIGHT + 100:
                    enemies.remove(e)
                
            if check_enemy_collisions():
                state = "GAME_OVER"
                sounds.bg_music.stop()

def on_mouse_down(pos):
    global state, audio_enabled
    if state == "MENU":
        if btn_start.is_clicked(pos):
            state = "PLAYING"
            build_level()
        elif btn_audio.is_clicked(pos):
            audio_enabled = not audio_enabled
        elif btn_exit.is_clicked(pos):
            exit()
    elif state in ["GAME_OVER", "VICTORY"]:
        state = "MENU"

pgzrun.go()
