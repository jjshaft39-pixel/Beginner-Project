from ursina import *
import random
import math
import threading
import winsound
import time as pytime
import os

app = Ursina()

# ---------- RETRO AUDIO ----------
music_enabled = True
game_over = False
SAVE_FILE = "best_score.txt"

def load_best_score():
    if os.path.exists(SAVE_FILE):
        try:
            return int(open(SAVE_FILE, "r").read().strip())
        except Exception:
            return 0
    return 0

def save_best_score(val):
    try:
        with open(SAVE_FILE, "w") as f:
            f.write(str(int(val)))
    except Exception:
        pass

def play_sfx(notes):
    def _run():
        for freq, dur in notes:
            try:
                winsound.Beep(int(freq), int(dur))
            except Exception:
                pass
    threading.Thread(target=_run, daemon=True).start()

def sfx_jump():
    play_sfx([(420, 35), (680, 45)])

def sfx_roll():
    play_sfx([(340, 35), (220, 45)])

def sfx_coin():
    play_sfx([(987, 30), (1318, 55)])

def sfx_hover():
    play_sfx([(520, 40), (780, 40), (1040, 60)])

def sfx_clip():
    play_sfx([(210, 65), (140, 85)])

def sfx_bust():
    play_sfx([(300, 70), (220, 70), (150, 90), (95, 180)])

def bgm_loop():
    pattern = [
        (131, 105), (131, 105), (165, 105), (196, 105),
        (220, 105), (196, 105), (165, 105), (147, 105),
        (131, 105), (131, 105), (247, 105), (220, 105),
        (196, 105), (165, 105), (147, 105), (110, 105),
    ]
    while True:
        if not music_enabled or game_over:
            pytime.sleep(0.12)
            continue
        for f, d in pattern:
            if not music_enabled or game_over:
                break
            try:
                winsound.Beep(f, d)
            except Exception:
                pass

threading.Thread(target=bgm_loop, daemon=True).start()

# ---------- WINDOW & ATMOSPHERE ----------
window.title = "SUBWAY DASH 3D"
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = True

scene.fog_color = color.rgb(24, 30, 56)
scene.fog_density = 0.011
Sky(color=color.rgb(18, 24, 48))

sun = DirectionalLight(shadows=False)
sun.look_at(Vec3(0.6, -1.6, -0.8))
AmbientLight(color=color.rgba(160, 175, 220, 0.65))

# ---------- TRACKS & TUNNEL ARCHES ----------
LANES = [-3.4, 0.0, 3.4]
TRACK_LEN = 220

Entity(
    model='cube',
    scale=(12.2, 0.4, TRACK_LEN),
    position=(0, -0.2, TRACK_LEN * 0.35),
    color=color.rgb(42, 46, 62),
    collider='box'
)

# Steel rails & sleepers
sleepers = []
for z_i in range(-16, 130, 5):
    sl = Entity(model='cube', scale=(10.6, 0.08, 0.6), position=(0, 0.02, z_i),
                color=color.rgb(28, 30, 38))
    sleepers.append(sl)

for lx in LANES:
    for offset in (-0.55, 0.55):
        Entity(model='cube', scale=(0.14, 0.18, TRACK_LEN),
               position=(lx + offset, 0.09, TRACK_LEN * 0.35),
               color=color.rgb(165, 178, 200))

# Side walls & overhead subway arches
arches = []
for side in (-6.2, 6.2):
    Entity(model='cube', scale=(0.5, 6.5, TRACK_LEN), position=(side, 3.2, TRACK_LEN * 0.35),
           color=color.rgb(34, 40, 62))
for z_i in range(12, 140, 28):
    a = Entity(position=(0, 0, z_i))
    Entity(parent=a, model='cube', scale=(0.45, 7.2, 0.45), position=(-6.0, 3.6, 0),
           color=color.cyan, unlit=True)
    Entity(parent=a, model='cube', scale=(0.45, 7.2, 0.45), position=(6.0, 3.6, 0),
           color=color.cyan, unlit=True)
    Entity(parent=a, model='cube', scale=(12.6, 0.45, 0.5), position=(0, 7.2, 0),
           color=color.orange, unlit=True)
    arches.append(a)

# ---------- RUNNER CHARACTER (VISIBLE 3RD PERSON) ----------
player_root = Entity(position=(0, 0.0, 0))
player_body_pivot = Entity(parent=player_root)

torso = Entity(parent=player_body_pivot, model='cube', scale=(0.82, 1.05, 0.48),
               position=(0, 1.35, 0), color=color.azure)
hoodie_stripe = Entity(parent=torso, model='cube', scale=(1.04, 0.25, 1.05),
                       position=(0, 0.15, 0), color=color.orange, unlit=True)
head = Entity(parent=player_body_pivot, model='cube', scale=(0.58, 0.58, 0.58),
              position=(0, 2.2, 0), color=color.rgb(245, 200, 165))
cap = Entity(parent=head, model='cube', scale=(1.06, 0.32, 1.25),
             position=(0, 0.34, 0.08), color=color.red)

leg_l_pivot = Entity(parent=player_body_pivot, position=(-0.22, 0.85, 0))
Entity(parent=leg_l_pivot, model='cube', scale=(0.28, 0.85, 0.32), position=(0, -0.42, 0),
       color=color.rgb(45, 55, 85))
leg_r_pivot = Entity(parent=player_body_pivot, position=(0.22, 0.85, 0))
Entity(parent=leg_r_pivot, model='cube', scale=(0.28, 0.85, 0.32), position=(0, -0.42, 0),
       color=color.rgb(45, 55, 85))

arm_l_pivot = Entity(parent=player_body_pivot, position=(-0.56, 1.75, 0))
Entity(parent=arm_l_pivot, model='cube', scale=(0.24, 0.72, 0.26), position=(0, -0.32, 0),
       color=color.azure)
arm_r_pivot = Entity(parent=player_body_pivot, position=(0.56, 1.75, 0))
Entity(parent=arm_r_pivot, model='cube', scale=(0.24, 0.72, 0.26), position=(0, -0.32, 0),
       color=color.azure)

hoverboard = Entity(parent=player_root, model='cube', scale=(1.05, 0.16, 2.1),
                    position=(0, 0.18, 0), color=color.lime, unlit=True, enabled=False)

# ---------- PURSUER (INSPECTOR + GUARD DOG) ----------
chaser_root = Entity(position=(0, 0.0, -7.5))
chaser_torso = Entity(parent=chaser_root, model='cube', scale=(0.95, 1.15, 0.54),
                      position=(0, 1.4, 0), color=color.rgb(30, 34, 48))
Entity(parent=chaser_torso, model='cube', scale=(1.06, 0.2, 1.06), position=(0, -0.25, 0),
       color=color.yellow, unlit=True)
Entity(parent=chaser_root, model='cube', scale=(0.6, 0.6, 0.6), position=(0, 2.3, 0),
       color=color.rgb(235, 185, 155))
Entity(parent=chaser_root, model='cube', scale=(0.72, 0.24, 0.72), position=(0, 2.66, 0),
       color=color.rgb(20, 22, 30))

c_leg_l = Entity(parent=chaser_root, position=(-0.25, 0.85, 0))
Entity(parent=c_leg_l, model='cube', scale=(0.3, 0.85, 0.32), position=(0, -0.42, 0), color=color.black)
c_leg_r = Entity(parent=chaser_root, position=(0.25, 0.85, 0))
Entity(parent=c_leg_r, model='cube', scale=(0.3, 0.85, 0.32), position=(0, -0.42, 0), color=color.black)

# Guard dog beside the inspector
dog = Entity(parent=chaser_root, model='cube', scale=(0.65, 0.68, 1.25), position=(1.25, 0.45, 0.6),
             color=color.rgb(110, 68, 36))
Entity(parent=dog, model='cube', scale=(0.72, 0.65, 0.55), position=(0, 0.45, 0.58),
       color=color.rgb(85, 50, 26))

# Chase camera
camera.parent = None
camera.position = (0, 5.4, -12.8)
camera.look_at((0, 1.7, 14))
camera.fov = 72

# ---------- GAME STATE ----------
lane_idx = 1
target_x = LANES[lane_idx]
speed = 32.0
vy = 0.0
grounded = True
roll_timer = 0.0
hover_timer = 0.0
hover_charges = 5
chase_dist = 7.5        # distance behind player (0 = busted!)
stumble_flash = 0.0
coins = 0
score = 0
best_score = load_best_score()
anim_phase = 0.0
shake_mag = 0.0

vehicles = []
obstacles = []
coin_items = []
particles = []

# ---------- HUD ----------
score_txt = Text(text="SCORE 0", position=(-0.85, 0.45), scale=1.6, color=color.white)
best_txt = Text(text=f"BEST {best_score}", position=(-0.85, 0.39), scale=1.05, color=color.rgba(1, 1, 1, 0.75))
coin_txt = Text(text="COINS 0", position=(0.58, 0.45), scale=1.55, color=color.gold)
hover_txt = Text(text=f"HOVERBOARDS: {hover_charges} [SPACE/B]", position=(0.35, 0.39), scale=1.0, color=color.lime)

chase_bg = Entity(parent=camera.ui, model='quad', scale=(0.52, 0.032), position=(0, 0.44),
                  color=color.rgba(0, 0, 0, 0.6))
chase_bar = Entity(parent=camera.ui, model='quad', scale=(0.25, 0.022), position=(-0.13, 0.44),
                   color=color.red)
chase_lbl = Text(text="CHASER", position=(0, 0.475), origin=(0, 0), scale=0.85, color=color.orange)

hint_txt = Text(
    text="[A/D or ←/→] Lane  |  [W/↑] Jump  |  [S/↓] Roll  |  [SPACE/B] Hoverboard  |  [M] Mute",
    position=(0, -0.48), origin=(0, 0), scale=0.72, color=color.rgba(1, 1, 1, 0.7)
)
pop_txt = Text(text="", origin=(0, 0), y=0.2, scale=2.0, color=color.gold)
pop_timer = 0.0

over_title = Text(text="", origin=(0, 0), y=0.08, scale=3.2, color=color.red)
over_sub = Text(text="", origin=(0, 0), y=-0.06, scale=1.35, color=color.blue)

def show_pop(msg, col=color.gold):
    global pop_timer
    pop_txt.text = msg
    pop_txt.color = col
    pop_timer = 0.8

def spawn_burst(pos, col=color.gold, n=10):
    for _ in range(n):
        p = Entity(model='cube', color=col, scale=random.uniform(0.14, 0.3), position=pos, unlit=True)
        vel = Vec3(random.uniform(-6, 6), random.uniform(2, 8), random.uniform(-6, 6))
        particles.append({'e': p, 'v': vel, 'life': random.uniform(0.25, 0.55)})

def spawn_vehicle(z_pos=115):
    l = random.choice([0, 1, 2])
    is_train = random.random() < 0.45
    sx = 2.15 if is_train else 1.88
    sy = 3.6 if is_train else 1.45
    sz = 16.0 if is_train else 4.6
    col = color.rgb(215, 55, 65) if is_train else random.choice([
        color.rgb(245, 195, 35), color.rgb(55, 145, 235), color.rgb(235, 235, 245)
    ])
    e = Entity(model='cube', scale=(sx, sy, sz), position=(LANES[l], sy * 0.5, z_pos),
               color=col, collider='box')
    # Headlights & taillights
    Entity(parent=e, model='cube', scale=(0.82, 0.14, 0.06), position=(0, -0.18, -0.52),
           color=color.red, unlit=True)
    Entity(parent=e, model='cube', scale=(0.82, 0.16, 0.06), position=(0, -0.15, 0.52),
           color=color.yellow, unlit=True)
    vehicles.append({'e': e, 'lane': l, 'h': sy, 'is_train': is_train})

def spawn_barrier(z_pos=95):
    l = random.choice([0, 1, 2])
    high = random.random() < 0.35
    if high:
        # Overhead barrier (slide/roll under)
        e = Entity(model='cube', scale=(2.2, 1.3, 0.45), position=(LANES[l], 2.05, z_pos),
                   color=color.rgb(255, 110, 20), collider='box')
        obstacles.append({'e': e, 'kind': 'high'})
    else:
        # Low barrier (jump over)
        e = Entity(model='cube', scale=(2.2, 1.05, 0.45), position=(LANES[l], 0.52, z_pos),
                   color=color.rgb(230, 45, 95), collider='box')
        obstacles.append({'e': e, 'kind': 'low'})

def spawn_coin_arc(z_pos=88):
    l = random.choice([0, 1, 2])
    for i in range(5):
        y_arc = 1.0 + math.sin((i / 4) * math.pi) * 2.1
        c = Entity(model='cylinder', rotation=(0, 0, 90), scale=(0.65, 0.16, 0.65),
                   position=(LANES[l], y_arc, z_pos + i * 3.0), color=color.gold, unlit=True)
        coin_items.append(c)

for z in range(38, 128, 28):
    spawn_vehicle(z)
for z in range(28, 120, 24):
    spawn_barrier(z)
for z in range(22, 115, 26):
    spawn_coin_arc(z)

def trigger_bust():
    global game_over, shake_mag, best_score
    if game_over:
        return
    game_over = True
    shake_mag = 0.8
    chaser_root.z = player_root.z - 1.1
    sfx_bust()
    if score > best_score:
        best_score = score
        save_best_score(best_score)
        best_txt.text = f"BEST {best_score}"
    over_title.text = "BUSTED!"
    over_sub.text = f"SCORE {score}  |  COINS {coins}  |  PRESS [R] TO RUN AGAIN"

def reset_game():
    global lane_idx, target_x, speed, vy, grounded, roll_timer, hover_timer, hover_charges
    global chase_dist, stumble_flash, coins, score, game_over, shake_mag
    for v in vehicles:
        destroy(v['e'])
    vehicles.clear()
    for o in obstacles:
        destroy(o['e'])
    obstacles.clear()
    for c in coin_items:
        destroy(c)
    coin_items.clear()

    lane_idx = 1
    target_x = LANES[lane_idx]
    player_root.position = (0, 0, 0)
    player_body_pivot.rotation = (0, 0, 0)
    player_body_pivot.scale = (1, 1, 1)
    hoverboard.enabled = False
    vy = 0.0
    grounded = True
    roll_timer = 0.0
    hover_timer = 0.0
    hover_charges = 2
    chase_dist = 7.5
    stumble_flash = 0.0
    coins = 0
    score = 0
    speed = 32.0
    shake_mag = 0.0
    game_over = False

    over_title.text = ""
    over_sub.text = ""
    pop_txt.text = ""
    coin_txt.text = "COINS 0"
    hover_txt.text = f"HOVERBOARDS: {hover_charges} [SPACE/B]"

    for z in range(38, 128, 28):
        spawn_vehicle(z)
    for z in range(28, 120, 24):
        spawn_barrier(z)
    for z in range(22, 115, 26):
        spawn_coin_arc(z)

def activate_hoverboard():
    global hover_timer, hover_charges, chase_dist
    if hover_timer <= 0 and hover_charges > 0 and not game_over:
        hover_charges -= 1
        hover_timer = 7.5
        chase_dist = min(11.5, chase_dist + 4.0)
        hover_txt.text = f"HOVERBOARDS: {hover_charges} [SPACE/B]"
        sfx_hover()
        show_pop("HOVERBOARD!", color.lime)

def input(key):
    global lane_idx, target_x, vy, grounded, roll_timer, music_enabled
    if key == 'escape':
        application.quit()
    if key == 'm':
        music_enabled = not music_enabled
        show_pop("MUSIC ON" if music_enabled else "MUSIC MUTED", color.white)
    if key == 'r' and game_over:
        reset_game()
        return
    if game_over:
        return
    if key in ('a', 'left arrow'):
        lane_idx = max(0, lane_idx - 1)
        target_x = LANES[lane_idx]
    if key in ('d', 'right arrow'):
        lane_idx = min(2, lane_idx + 1)
        target_x = LANES[lane_idx]
    if key in ('w', 'up arrow') and grounded:
        vy = 13.0
        grounded = False
        roll_timer = 0.0
        sfx_jump()
    if key in ('s', 'down arrow'):
        if not grounded:
            vy = -18.0
        roll_timer = 0.65
        sfx_roll()
    if key in ('space', 'b'):
        activate_hoverboard()

def update():
    global speed, vy, grounded, roll_timer, hover_timer, chase_dist, stumble_flash
    global coins, score, anim_phase, shake_mag, pop_timer

    dt = min(time.dt, 0.05)

    if pop_timer > 0:
        pop_timer -= dt
        if pop_timer <= 0:
            pop_txt.text = ""

    for p in particles[:]:
        p['v'].y -= 24 * dt
        p['e'].position += p['v'] * dt
        p['life'] -= dt
        p['e'].scale *= 0.94
        if p['life'] <= 0:
            destroy(p['e'])
            particles.remove(p)

    if game_over:
        shake_mag = max(0, shake_mag - dt * 1.5)
        camera.position = lerp(camera.position, Vec3(player_root.x, 4.2, -9.8), dt * 3)
        camera.look_at((player_root.x, 1.6, 2))
        return

    # Speed ramp & score
    speed = min(62.0, 32.0 + score / 1800.0)
    score += int(speed * dt * 3.0)
    score_txt.text = f"SCORE {score}"

    # Lateral movement & lean
    prev_x = player_root.x
    player_root.x = lerp(player_root.x, target_x, dt * 14)
    lean = (prev_x - player_root.x) * 24
    player_body_pivot.rotation_z = lerp(player_body_pivot.rotation_z, lean, dt * 12)

    # Jump & hoverboard
    if hover_timer > 0:
        hover_timer -= dt
        hoverboard.enabled = True
        player_root.y = lerp(player_root.y, 0.55, dt * 10)
        grounded = True
    else:
        hoverboard.enabled = False
        if not grounded:
            vy -= 34 * dt
            player_root.y += vy * dt
            if player_root.y <= 0.0:
                player_root.y = 0.0
                vy = 0.0
                grounded = True

    # Roll / slide
    if roll_timer > 0:
        roll_timer -= dt
        player_body_pivot.scale_y = lerp(player_body_pivot.scale_y, 0.45, dt * 18)
        player_body_pivot.rotation_x += 540 * dt
    else:
        player_body_pivot.scale_y = lerp(player_body_pivot.scale_y, 1.0, dt * 14)
        player_body_pivot.rotation_x = lerp(player_body_pivot.rotation_x, 0, dt * 14)

    # Running leg & arm animation
    anim_phase += speed * dt * 0.45
    swing = math.sin(anim_phase) * 42
    leg_l_pivot.rotation_x = swing
    leg_r_pivot.rotation_x = -swing
    arm_l_pivot.rotation_x = -swing * 0.85
    arm_r_pivot.rotation_x = swing * 0.85

    # Chaser animation & gradual recovery
    c_swing = math.sin(anim_phase * 1.15) * 48
    c_leg_l.rotation_x = c_swing
    c_leg_r.rotation_x = -c_swing
    chase_dist = min(7.8 if hover_timer <= 0 else 11.5, chase_dist + dt * 0.55)
    chaser_root.x = lerp(chaser_root.x, player_root.x, dt * 6.5)
    chaser_root.z = lerp(chaser_root.z, -chase_dist, dt * 6)

    if stumble_flash > 0:
        stumble_flash -= dt
        torso.color = color.red if int(stumble_flash * 20) % 2 == 0 else color.azure
    else:
        torso.color = color.azure

    # Chase meter HUD
    ratio = max(0.0, min(1.0, (11.5 - chase_dist) / 11.5))
    chase_bar.scale_x = max(0.01, 0.50 * ratio)
    chase_bar.x = -0.25 + chase_bar.scale_x * 0.5

    # Scroll track
    for sl in sleepers:
        sl.z -= speed * dt
        if sl.z < -22:
            sl.z += 145
    for a in arches:
        a.z -= speed * dt
        if a.z < -24:
            a.z += 128

    # Coins
    for c in coin_items[:]:
        c.z -= speed * dt
        c.rotation_y += 180 * dt
        if abs(c.z - player_root.z) < 1.5 and abs(c.x - player_root.x) < 1.3 and abs(c.y - (player_root.y + 1.2)) < 1.8:
            coins += 1
            score += 50
            coin_txt.text = f"COINS {coins}"
            sfx_coin()
            spawn_burst(c.position, color.gold, 6)
            destroy(c)
            coin_items.remove(c)
        elif c.z < -18:
            destroy(c)
            coin_items.remove(c)
            if len(coin_items) < 18:
                spawn_coin_arc(random.uniform(98, 128))

    # Obstacles
    sliding = roll_timer > 0
    for o in obstacles[:]:
        e = o['e']
        e.z -= speed * dt
        if abs(e.z - player_root.z) < 1.1 and abs(e.x - player_root.x) < 1.25:
            blocked = (o['kind'] == 'low' and player_root.y < 0.95) or (o['kind'] == 'high' and not sliding and player_root.y < 1.6)
            if blocked:
                if hover_timer > 0:
                    hover_timer = 0
                    hoverboard.enabled = False
                    show_pop("BOARD SAVED YOU!", color.lime)
                    destroy(e)
                    obstacles.remove(o)
                    continue
                chase_dist -= 4.2
                stumble_flash = 0.6
                shake_mag = 0.45
                sfx_clip()
                show_pop("CLIPPED!", color.red)
                destroy(e)
                obstacles.remove(o)
                if chase_dist <= 1.4:
                    trigger_bust()
                    return
                continue
        if e.z < -18:
            destroy(e)
            obstacles.remove(o)
            spawn_barrier(random.uniform(102, 130))

    # Trains & street cars
    for v in vehicles[:]:
        e = v['e']
        e.z -= (speed * 0.72 if v['is_train'] else speed * 0.58) * dt
        half_z = e.scale_z * 0.48
        if (e.z - half_z) < player_root.z + 0.8 and (e.z + half_z) > player_root.z - 0.8:
            if abs(e.x - player_root.x) < (e.scale_x * 0.45 + 0.55) and player_root.y < v['h'] - 0.25:
                if hover_timer > 0:
                    hover_timer = 0
                    hoverboard.enabled = False
                    spawn_burst(player_root.position + Vec3(0, 1, 0), color.lime, 14)
                    show_pop("BOARD BROKEN!", color.orange)
                    destroy(e)
                    vehicles.remove(v)
                    continue
                trigger_bust()
                return
        if e.z < -34:
            destroy(e)
            vehicles.remove(v)
            spawn_vehicle(random.uniform(108, 138))

    # Camera follow with subtle shake
    shake_mag = max(0, shake_mag - dt * 1.8)
    jitter = Vec3(random.uniform(-1, 1), random.uniform(-1, 1), 0) * shake_mag * 0.3
    desired_cam = Vec3(player_root.x * 0.72, 5.2 + player_root.y * 0.35, -12.6) + jitter
    camera.position = lerp(camera.position, desired_cam, dt * 8)
    camera.look_at((player_root.x * 0.65, 1.7 + player_root.y * 0.25, 15))

app.run()