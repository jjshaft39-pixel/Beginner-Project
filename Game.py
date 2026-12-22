from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random
import math
import threading
import winsound
import time as pytime

app = Ursina()

# ---------- CLASSIC ARCADE SOUND EFFECTS ----------
def play_sfx(freqs_and_durations):
    """Plays a sequence of (frequency_hz, duration_ms) tones in the background."""
    def _run():
        for freq, dur in freqs_and_durations:
            winsound.Beep(freq, dur)
    threading.Thread(target=_run, daemon=True).start()

def sfx_shoot():
    play_sfx([(1200, 35), (850, 35), (500, 45)])

def sfx_hit():
    play_sfx([(950, 25)])

def sfx_explosion():
    play_sfx([(260, 45), (180, 55), (110, 90)])

def sfx_reload():
    play_sfx([(350, 50), (600, 60), (900, 80)])

def sfx_damage():
    play_sfx([(160, 80), (120, 100)])

def sfx_wave_clear():
    play_sfx([(523, 80), (659, 80), (784, 80), (1046, 160)])

# ---------- CLASSIC RETRO BACKGROUND MUSIC ----------
music_enabled = True

def background_music_loop():
    """Loops a driving retro cyber-arcade synth bassline."""
    track = [
        (110, 140), (110, 140), (131, 140), (110, 140),
        (147, 140), (110, 140), (131, 140), (98,  140),
        (110, 140), (110, 140), (165, 140), (147, 140),
        (131, 140), (110, 140), (98,  140), (82,  140),
    ]
    while True:
        if not music_enabled or game_over:
            pytime.sleep(0.15)
            continue
        for freq, dur in track:
            if not music_enabled or game_over:
                break
            if freq > 0:
                winsound.Beep(freq, dur)
            else:
                pytime.sleep(dur / 1000)

# ---------- WINDOW & ATMOSPHERE ----------
window.title = "NEON ARENA FPS"
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = True
window.fps_counter.position = (0.75, 0.45)

scene.fog_color = color.rgb(10, 12, 24)
scene.fog_density = 0.018
Sky(color=color.rgb(8, 10, 22))

sun = DirectionalLight(shadows=True)
sun.look_at(Vec3(1, -1.5, -1))
AmbientLight(color=color.rgba(90, 110, 160, 0.45))

# ---------- ARENA ----------
ARENA_SIZE = 44
ground = Entity(
    model='plane',
    texture='white_cube',
    texture_scale=(22, 22),
    scale=(ARENA_SIZE, 1, ARENA_SIZE),
    color=color.rgb(22, 26, 40),
    collider='box'
)

wall_height = 6
wall_specs = [
    ((0, wall_height / 2, ARENA_SIZE / 2), (ARENA_SIZE, wall_height, 1)),
    ((0, wall_height / 2, -ARENA_SIZE / 2), (ARENA_SIZE, wall_height, 1)),
    ((ARENA_SIZE / 2, wall_height / 2, 0), (1, wall_height, ARENA_SIZE)),
    ((-ARENA_SIZE / 2, wall_height / 2, 0), (1, wall_height, ARENA_SIZE)),
]
for pos, scl in wall_specs:
    Entity(model='cube', position=pos, scale=scl, color=color.rgb(18, 22, 36), collider='box')
    Entity(model='cube', position=(pos[0], wall_height, pos[2]),
           scale=(scl[0], 0.25, scl[2]), color=color.cyan, unlit=True)

pillar_positions = [
    (-10, -10), (10, -10), (-10, 10), (10, 10),
    (0, -13), (0, 13), (-13, 0), (13, 0)
]
for px, pz in pillar_positions:
    h = random.uniform(3.5, 6.0)
    Entity(model='cube', position=(px, h / 2, pz), scale=(2.5, h, 2.5),
           color=color.rgb(30, 35, 52), texture='white_cube', collider='box')
    Entity(model='cube', position=(px, h + 0.1, pz), scale=(2.6, 0.15, 2.6),
           color=color.magenta, unlit=True)

# ---------- PLAYER ----------
player = FirstPersonController(y=2, speed=9, jump_height=2.2)
player.cursor.color = color.cyan
player.cursor.scale = 0.008

max_hp = 550
hp = max_hp
score = 0
wave = 1
ammo = 15
max_ammo = 15
is_reloading = False
game_over = False
shoot_cooldown = 0.0

# Start background music thread after game_over is defined
threading.Thread(target=background_music_loop, daemon=True).start()

# ---------- 3D SCI-FI BLASTER ----------
gun_root = Entity(parent=camera, position=(0.35, -0.3, 0.65), rotation=(0, -4, 0))
gun_body = Entity(parent=gun_root, model='cube', scale=(0.14, 0.16, 0.65),
                  color=color.rgb(35, 40, 55))
gun_barrel = Entity(parent=gun_root, model='cube', position=(0, 0.04, 0.42),
                    scale=(0.06, 0.06, 0.35), color=color.rgb(20, 22, 30))
gun_glow = Entity(parent=gun_root, model='cube', position=(0, 0.09, 0.15),
                  scale=(0.05, 0.03, 0.5), color=color.cyan, unlit=True)
muzzle_flash = Entity(parent=gun_root, model='sphere', position=(0, 0.04, 0.65),
                      scale=0.0, color=color.yellow, unlit=True)

gun_base_pos = Vec3(0.35, -0.3, 0.65)

# ---------- HUD ----------
hp_bg = Entity(parent=camera.ui, model='quad', color=color.rgba(0, 0, 0, 0.63),
               scale=(0.42, 0.04), position=(-0.64, -0.42))
hp_bar = Entity(parent=camera.ui, model='quad', color=color.lime,
                scale=(0.4, 0.025), position=(-0.64, -0.42))
hp_text = Text(text=f"HP: {hp}", position=(-0.83, -0.365), scale=1.2, color=color.white)

score_text = Text(text=f"SCORE: {score}", position=(-0.85, 0.45), scale=1.6, color=color.cyan)
wave_text = Text(text=f"WAVE {wave}", position=(0, 0.45), origin=(0, 0), scale=1.6, color=color.magenta)
ammo_text = Text(text=f"{ammo} / {max_ammo}", position=(0.72, -0.42), origin=(0, 0), scale=1.8, color=color.yellow)
reload_hint = Text(text="[R] RELOAD  |  [LMB] SHOOT  |  [M] MUSIC  |  [ESC] QUIT",
                   position=(0, -0.46), origin=(0, 0), scale=0.85, color=color.rgba(1, 1, 1, 0.55))

# Fixed: rgba values use 0.0 to 1.0 in Ursina
damage_flash = Entity(parent=camera.ui, model='quad', scale=(2, 2),
                      color=color.rgba(1, 0, 0, 0))
game_over_text = Text(text="", origin=(0, 0), scale=3.5, color=color.red)
restart_text = Text(text="", origin=(0, 0), y=-0.12, scale=1.4, color=color.white)

# ---------- EFFECTS ----------
particles = []
tracers = []
enemies = []

def spawn_explosion(pos, col=color.orange, count=12):
    for _ in range(count):
        p = Entity(
            model='cube',
            color=col,
            scale=random.uniform(0.12, 0.28),
            position=pos,
            unlit=True
        )
        vel = Vec3(random.uniform(-6, 6), random.uniform(2, 8), random.uniform(-6, 6))
        particles.append({'e': p, 'v': vel, 'life': random.uniform(0.35, 0.7)})

def spawn_tracer(start_pos, end_pos):
    dist = distance(start_pos, end_pos)
    t = Entity(model='cube', color=color.cyan, unlit=True,
               scale=(0.03, 0.03, max(dist, 0.1)))
    t.position = (start_pos + end_pos) / 2
    t.look_at(end_pos)
    tracers.append({'e': t, 'life': 0.08})

# ---------- ENEMIES ----------
class DroneEnemy(Entity):
    def __init__(self, position, speed=3.5, max_health=3):
        super().__init__(
            model='cube',
            color=color.rgb(45, 15, 25),
            scale=(1.2, 1.2, 1.2),
            position=position,
            collider='box'
        )
        self.speed = speed
        self.max_health = max_health
        self.health = max_health
        self.hit_flash = 0
        self.bob_offset = random.uniform(0, 6.28)
        self.attack_cooldown = 0

        self.eye = Entity(parent=self, model='cube', position=(0, 0.1, 0.52),
                          scale=(0.7, 0.22, 0.15), color=color.red, unlit=True)
        self.hp_bg = Entity(parent=self, model='quad', position=(0, 1.0, 0),
                            scale=(1.2, 0.16), color=color.black, billboard=True, unlit=True)
        self.hp_fill = Entity(parent=self, model='quad', position=(0, 1.0, 0),
                              scale=(1.1, 0.1), color=color.red, billboard=True, unlit=True)

    def take_damage(self, amount=1):
        global score
        self.health -= amount
        self.hit_flash = 0.1
        self.color = color.white
        ratio = max(self.health / self.max_health, 0)
        self.hp_fill.scale_x = 1.1 * ratio

        if self.health <= 0:
            sfx_explosion()
            spawn_explosion(self.position, color.rgb(255, 60, 120), count=16)
            score += 100 * wave
            score_text.text = f"SCORE: {score}"
            if self in enemies:
                enemies.remove(self)
            destroy(self)
        else:
            sfx_hit()

def spawn_wave(wave_num):
    count = 3 + wave_num * 2
    for _ in range(count):
        while True:
            x = random.uniform(-ARENA_SIZE / 2 + 3, ARENA_SIZE / 2 - 3)
            z = random.uniform(-ARENA_SIZE / 2 + 3, ARENA_SIZE / 2 - 3)
            if distance(Vec3(x, 1.5, z), player.position) > 10:
                break
        e = DroneEnemy(
            position=(x, 1.5, z),
            speed=3.0 + wave_num * 0.45,
            max_health=2 + wave_num // 2
        )
        enemies.append(e)

spawn_wave(wave)

# ---------- SHOOTING & RELOAD ----------
def finish_reload():
    global ammo, is_reloading
    ammo = max_ammo
    is_reloading = False
    ammo_text.text = f"{ammo} / {max_ammo}"
    ammo_text.color = color.yellow
    gun_root.rotation = Vec3(0, -4, 0)

def reload_gun():
    global is_reloading
    if is_reloading or ammo == max_ammo or game_over:
        return
    is_reloading = True
    sfx_reload()
    ammo_text.text = "RELOADING..."
    ammo_text.color = color.orange
    gun_root.animate_rotation_x(-35, duration=0.25)
    invoke(finish_reload, delay=0.9)

def shoot():
    global ammo, shoot_cooldown
    if game_over or is_reloading or shoot_cooldown > 0:
        return
    if ammo <= 0:
        reload_gun()
        return

    ammo -= 1
    shoot_cooldown = 0.14
    ammo_text.text = f"{ammo} / {max_ammo}"
    if ammo <= 3:
        ammo_text.color = color.red

    gun_root.position = gun_base_pos + Vec3(0, 0.03, -0.14)
    gun_root.rotation_x = -8
    muzzle_flash.scale = 0.28
    sfx_shoot()

    hit = raycast(camera.world_position, camera.forward, distance=100, ignore=[player, gun_root])
    start = muzzle_flash.world_position
    end = hit.world_point if hit.hit else camera.world_position + camera.forward * 60
    spawn_tracer(start, end)

    if hit.hit:
        if isinstance(hit.entity, DroneEnemy):
            spawn_explosion(hit.world_point, color.cyan, count=6)
            hit.entity.take_damage(1)
        else:
            spawn_explosion(hit.world_point, color.yellow, count=4)

def take_player_damage(amount):
    global hp, game_over
    if game_over:
        return
    hp = max(0, hp - amount)
    hp_text.text = f"HP: {hp}"
    ratio = hp / max_hp
    hp_bar.scale_x = 0.4 * ratio
    hp_bar.color = color.lime if ratio > 0.5 else (color.orange if ratio > 0.25 else color.red)
    damage_flash.color = color.rgba(1, 0, 0, 0.35)
    sfx_damage()

    if hp <= 0:
        game_over = True
        game_over_text.text = "SYSTEM OFFLINE"
        restart_text.text = f"Final Score: {score}  |  Press [R] to Restart  |  [ESC] to Quit"
        mouse.locked = False

def restart_game():
    global hp, score, wave, ammo, is_reloading, game_over
    for e in enemies[:]:
        destroy(e)
    enemies.clear()

    hp = max_hp
    score = 0
    wave = 1
    ammo = max_ammo
    is_reloading = False
    game_over = False

    player.position = (0, 2, 0)
    hp_text.text = f"HP: {hp}"
    hp_bar.scale_x = 0.4
    hp_bar.color = color.lime
    score_text.text = f"SCORE: {score}"
    wave_text.text = f"WAVE {wave}"
    ammo_text.text = f"{ammo} / {max_ammo}"
    ammo_text.color = color.yellow
    game_over_text.text = ""
    restart_text.text = ""
    mouse.locked = True
    spawn_wave(wave)

# ---------- INPUT ----------
def input(key):
    global music_enabled
    if key == 'escape':
        application.quit()
    if key == 'left mouse down':
        shoot()
    if key == 'm':
        music_enabled = not music_enabled
    if key == 'r':
        if game_over:
            restart_game()
        else:
            reload_gun()

# ---------- GAME LOOP ----------
def update():
    global shoot_cooldown, wave
    dt = time.dt

    shoot_cooldown = max(0, shoot_cooldown - dt)
    gun_root.position = lerp(gun_root.position, gun_base_pos, dt * 14)
    if not is_reloading:
        gun_root.rotation_x = lerp(gun_root.rotation_x, 0, dt * 14)
    muzzle_flash.scale = max(0, muzzle_flash.scale_x - dt * 3.5)

    if damage_flash.color.a > 0:
        damage_flash.color = color.rgba(1, 0, 0, max(0, damage_flash.color.a - dt * 1.5))

    for p in particles[:]:
        p['v'].y -= 18 * dt
        p['e'].position += p['v'] * dt
        p['life'] -= dt
        p['e'].scale *= 0.96
        if p['life'] <= 0:
            destroy(p['e'])
            particles.remove(p)

    for t in tracers[:]:
        t['life'] -= dt
        if t['life'] <= 0:
            destroy(t['e'])
            tracers.remove(t)

    if game_over:
        return

    if player.y < -10:
        player.position = (0, 2, 0)

    if len(enemies) == 0:
        sfx_wave_clear()
        wave += 1
        wave_text.text = f"WAVE {wave}"
        spawn_wave(wave)

    for e in enemies[:]:
        if e.hit_flash > 0:
            e.hit_flash -= dt
            if e.hit_flash <= 0:
                e.color = color.rgb(45, 15, 25)

        dir_vec = player.position - e.position
        dir_vec.y = 0
        dist = dir_vec.length()
        if dist > 0.1:
            e.position += dir_vec.normalized() * e.speed * dt
        e.y = 1.5 + math.sin(time.time() * 4 + e.bob_offset) * 0.25
        e.look_at(Vec3(player.x, e.y, player.z))

        e.attack_cooldown = max(0, e.attack_cooldown - dt)
        if dist < 2.2 and e.attack_cooldown <= 0:
            take_player_damage(12)
            e.attack_cooldown = 0.8

app.run()