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

def sfx_nitro():
    play_sfx([(320, 35), (520, 35), (780, 50)])

def sfx_roll():
    play_sfx([(600, 25), (850, 25), (1100, 30)])

def sfx_takedown():
    play_sfx([(240, 45), (140, 65), (90, 90)])

def sfx_near_miss():
    play_sfx([(1050, 22), (1320, 28)])

def sfx_crash():
    play_sfx([(150, 90), (95, 140)])

def sfx_pad():
    play_sfx([(587, 35), (880, 55)])

def bgm_loop():
    pattern = [
        (110, 115), (110, 115), (147, 115), (110, 115),
        (165, 115), (147, 115), (131, 115), (98,  115),
        (110, 115), (110, 115), (196, 115), (165, 115),
        (147, 115), (131, 115), (110, 115), (82,  115),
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
window.title = "ASPHALT ZERO // 3D CYBER RACER"
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = True

scene.fog_color = color.rgb(10, 8, 26)
scene.fog_density = 0.011
Sky(color=color.rgb(6, 5, 18))

sun = DirectionalLight(shadows=False)
sun.look_at(Vec3(0.5, -1.5, -1))
AmbientLight(color=color.rgba(120, 110, 190, 0.55))

# ---------- HIGHWAY & CYBER GANTRIES ----------
LANES = [-4.2, 0.0, 4.2]
ROAD_LEN = 220

road = Entity(
    model='cube',
    scale=(15.5, 0.4, ROAD_LEN),
    position=(0, -0.2, ROAD_LEN * 0.35),
    color=color.rgb(18, 20, 34),
    collider='box'
)

# Edge rails
for side in (-7.6, 7.6):
    Entity(model='cube', scale=(0.45, 0.9, ROAD_LEN), position=(side, 0.35, ROAD_LEN * 0.35),
           color=color.cyan, unlit=True)

# Scrolling lane stripes
stripes = []
for z_i in range(-15, 135, 10):
    for lx in (-2.1, 2.1):
        s = Entity(model='cube', scale=(0.18, 0.05, 4.2), position=(lx, 0.03, z_i),
                   color=color.rgba(0.2, 0.95, 1, 0.65), unlit=True)
        stripes.append(s)

# Overhead neon arches
gantries = []
for z_i in range(15, 145, 26):
    g = Entity(position=(0, 0, z_i))
    Entity(parent=g, model='cube', scale=(0.5, 9, 0.5), position=(-8.2, 4.5, 0),
           color=color.magenta, unlit=True)
    Entity(parent=g, model='cube', scale=(0.5, 9, 0.5), position=(8.2, 4.5, 0),
           color=color.magenta, unlit=True)
    Entity(parent=g, model='cube', scale=(17, 0.45, 0.6), position=(0, 9, 0),
           color=color.cyan, unlit=True)
    gantries.append(g)

# ---------- PLAYER HYPERCAR ----------
car_root = Entity(position=(0, 0.65, 0))
car_mesh = Entity(parent=car_root)
Entity(parent=car_mesh, model='cube', scale=(2.0, 0.55, 4.3), color=color.rgb(28, 32, 52))
Entity(parent=car_mesh, model='cube', scale=(1.55, 0.42, 2.0), position=(0, 0.42, -0.2),
       color=color.rgb(12, 16, 28))
# Neon underglow & taillights
underglow = Entity(parent=car_mesh, model='cube', scale=(2.15, 0.08, 4.1), position=(0, -0.26, 0),
                   color=color.cyan, unlit=True)
Entity(parent=car_mesh, model='cube', scale=(1.8, 0.16, 0.12), position=(0, 0.12, -2.18),
       color=color.red, unlit=True)
# Nitro twin thrusters
flame_l = Entity(parent=car_mesh, model='cone', scale=(0.25, 1.4, 0.25), rotation=(-90, 0, 0),
                 position=(-0.55, 0.05, -2.8), color=color.orange, unlit=True, enabled=False)
flame_r = Entity(parent=car_mesh, model='cone', scale=(0.25, 1.4, 0.25), rotation=(-90, 0, 0),
                 position=(0.55, 0.05, -2.8), color=color.orange, unlit=True, enabled=False)

# Chase camera
camera.parent = None
cam_base_offset = Vec3(0, 3.6, -8.2)
camera.position = car_root.position + cam_base_offset
camera.look_at(car_root.position + Vec3(0, 1.2, 10))
camera.fov = 78

# ---------- GAME STATE ----------
lane_idx = 1
target_x = LANES[lane_idx]
speed = 46.0
base_speed = 46.0
nitro = 35.0          # 0..100 (3 tiers: 33, 66, 100)
nitro_active = False
shockwave_timer = 0.0
roll_timer = 0.0
roll_dir = 1
vy = 0.0
grounded = True
score = 0
takedowns = 0
combo = 1
combo_timer = 0.0
best_score = load_best_score()
shake_mag = 0.0
near_miss_cooldown = 0.0

traffic = []
pads = []
particles = []

# ---------- SPEED LINES OVERLAY ----------
speed_lines = []
for _ in range(18):
    ang = random.uniform(0, math.tau)
    dist = random.uniform(0.42, 0.85)
    ln = Entity(
        parent=camera.ui,
        model='quad',
        scale=(0.006, random.uniform(0.14, 0.28)),
        position=(math.cos(ang) * dist, math.sin(ang) * dist),
        rotation_z=-math.degrees(ang) + 90,
        color=color.rgba(0.3, 0.95, 1, 0),
        enabled=False
    )
    speed_lines.append((ln, ang, dist))

flash_overlay = Entity(parent=camera.ui, model='quad', scale=(2.5, 2.5),
                       color=color.rgba(1, 1, 1, 0))

# ---------- HUD ----------
score_txt = Text(text="SCORE 0", position=(-0.85, 0.45), scale=1.6, color=color.cyan)
best_txt = Text(text=f"BEST {best_score}", position=(-0.85, 0.39), scale=1.05, color=color.rgba(1, 1, 1, 0.7))
combo_txt = Text(text="", position=(-0.85, 0.32), scale=1.4, color=color.yellow)
speed_txt = Text(text="180 KM/H", position=(0.64, -0.35), scale=1.9, color=color.white)
takedown_txt = Text(text="TAKEDOWNS 0", position=(0.56, 0.45), scale=1.25, color=color.magenta)

nitro_label = Text(text="NITRO", position=(-0.38, -0.37), scale=1.0, color=color.cyan)
nitro_bg = Entity(parent=camera.ui, model='quad', scale=(0.76, 0.045), position=(0, -0.43),
                  color=color.rgba(0, 0, 0, 0.65))
nitro_bar = Entity(parent=camera.ui, model='quad', scale=(0.26, 0.032), position=(-0.24, -0.43),
                   color=color.cyan)

hint_txt = Text(
    text="[A/D or ←/→] Steer  |  [SPACE] Jump  |  [Q/E] Barrel Roll  |  [SHIFT] Nitro  |  [M] Mute",
    position=(0, -0.482), origin=(0, 0), scale=0.72, color=color.rgba(1, 1, 1, 0.65)
)
status_pop = Text(text="", origin=(0, 0), y=0.22, scale=2.0, color=color.yellow)
status_timer = 0.0

over_title = Text(text="", origin=(0, 0), y=0.08, scale=3.2, color=color.red)
over_sub = Text(text="", origin=(0, 0), y=-0.06, scale=1.35, color=color.white)

def show_pop(msg, col=color.yellow):
    global status_timer
    status_pop.text = msg
    status_pop.color = col
    status_timer = 0.85

def spawn_sparks(pos, col=color.orange, n=14):
    for _ in range(n):
        p = Entity(model='cube', color=col, scale=random.uniform(0.14, 0.34), position=pos, unlit=True)
        vel = Vec3(random.uniform(-10, 10), random.uniform(2, 11), random.uniform(-12, 8))
        particles.append({'e': p, 'v': vel, 'life': random.uniform(0.25, 0.6)})

def spawn_traffic_car(z_pos=130):
    l = random.choice([0, 1, 2])
    is_truck = random.random() < 0.25
    sx = 2.3 if is_truck else 1.95
    sy = 2.1 if is_truck else 1.05
    sz = 6.6 if is_truck else 4.2
    col = color.rgb(210, 45, 95) if is_truck else random.choice([
        color.rgb(255, 140, 20), color.rgb(90, 60, 220), color.rgb(40, 210, 160)
    ])
    e = Entity(
        model='cube',
        scale=(sx, sy, sz),
        position=(LANES[l], sy * 0.5, z_pos),
        color=col,
        collider='box'
    )
    Entity(parent=e, model='cube', scale=(0.86, 0.14, 0.08), position=(0, 0.1, -0.53),
           color=color.red, unlit=True)
    traffic.append({
        'e': e,
        'lane': l,
        'spd': random.uniform(16, 26) if not is_truck else random.uniform(12, 18),
        'passed': False,
        'is_truck': is_truck
    })

def spawn_boost_pad(z_pos=115):
    l = random.choice([0, 1, 2])
    pad = Entity(model='cube', scale=(2.5, 0.08, 6.5), position=(LANES[l], 0.05, z_pos),
                 color=color.lime, unlit=True)
    pads.append(pad)

for z in range(38, 145, 18):
    spawn_traffic_car(z)
for z in range(55, 145, 36):
    spawn_boost_pad(z)

def trigger_roll(direction):
    global roll_timer, roll_dir, nitro
    if roll_timer <= 0 and not game_over:
        roll_timer = 0.52
        roll_dir = direction
        nitro = min(100, nitro + 8)
        sfx_roll()
        show_pop("BARREL ROLL!", color.cyan)

def trigger_crash(reason="WRECKED"):
    global game_over, shake_mag, nitro_active, best_score
    if game_over:
        return
    game_over = True
    nitro_active = False
    shake_mag = 0.75
    flash_overlay.color = color.rgba(1, 0.15, 0.15, 0.55)
    spawn_sparks(car_root.position, color.red, 28)
    sfx_crash()
    if score > best_score:
        best_score = score
        save_best_score(best_score)
        best_txt.text = f"BEST {best_score}"
    over_title.text = reason
    over_sub.text = f"SCORE {score}  |  TAKEDOWNS {takedowns}  |  PRESS [R] TO RETRY"

def reset_game():
    global lane_idx, target_x, speed, nitro, nitro_active, shockwave_timer
    global roll_timer, vy, grounded, score, takedowns, combo, combo_timer, game_over, shake_mag
    for item in traffic:
        destroy(item['e'])
    traffic.clear()
    for p in pads:
        destroy(p)
    pads.clear()

    lane_idx = 1
    target_x = LANES[lane_idx]
    car_root.position = (0, 0.65, 0)
    car_mesh.rotation = (0, 0, 0)
    speed = base_speed
    nitro = 35.0
    nitro_active = False
    shockwave_timer = 0.0
    roll_timer = 0.0
    vy = 0.0
    grounded = True
    score = 0
    takedowns = 0
    combo = 1
    combo_timer = 0.0
    shake_mag = 0.0
    game_over = False

    over_title.text = ""
    over_sub.text = ""
    status_pop.text = ""
    takedown_txt.text = "TAKEDOWNS 0"
    for z in range(38, 145, 18):
        spawn_traffic_car(z)
    for z in range(55, 145, 36):
        spawn_boost_pad(z)

def input(key):
    global lane_idx, target_x, vy, grounded, nitro_active, music_enabled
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
    if key == 'q':
        trigger_roll(1)
    if key == 'e':
        trigger_roll(-1)
    if key == 'space' and grounded:
        vy = 11.5
        grounded = False
    if key == 'shift' and nitro >= 18:
        nitro_active = True
        sfx_nitro()
        show_pop("NITRO BOOST!", color.orange)
    if key == 'shift up':
        nitro_active = False

def update():
    global speed, nitro, nitro_active, shockwave_timer, roll_timer, vy, grounded
    global score, takedowns, combo, combo_timer, shake_mag, near_miss_cooldown, status_timer

    dt = min(time.dt, 0.05)

    # Overlay fades
    if flash_overlay.color.a > 0:
        flash_overlay.color = color.rgba(1, 0.6, 0.2, max(0, flash_overlay.color.a - dt * 2.2))
    if status_timer > 0:
        status_timer -= dt
        if status_timer <= 0:
            status_pop.text = ""

    # Particles
    for p in particles[:]:
        p['v'].y -= 28 * dt
        p['e'].position += p['v'] * dt
        p['life'] -= dt
        p['e'].scale *= 0.94
        if p['life'] <= 0:
            destroy(p['e'])
            particles.remove(p)

    # Speed lines
    show_lines = (nitro_active or shockwave_timer > 0) and not game_over
    for ln, ang, dist in speed_lines:
        ln.enabled = show_lines
        if show_lines:
            pulse = 0.65 + 0.35 * math.sin(pytime.time() * 35 + ang * 5)
            ln.color = color.rgba(0.25, 0.95, 1, 0.55 * pulse)

    if game_over:
        shake_mag = max(0, shake_mag - dt * 1.4)
        camera.position = lerp(camera.position, car_root.position + Vec3(0, 5.5, -11), dt * 3)
        camera.look_at(car_root.position)
        return

    # Combo decay
    if combo_timer > 0:
        combo_timer -= dt
        if combo_timer <= 0:
            combo = 1
    combo_txt.text = f"x{combo} COMBO" if combo > 1 else ""

    # Nitro & speed
    if nitro_active:
        nitro = max(0, nitro - dt * 26)
        if nitro <= 0:
            nitro_active = False
    else:
        nitro = min(100, nitro + dt * 4.5)

    shockwave_timer = max(0, shockwave_timer - dt)
    near_miss_cooldown = max(0, near_miss_cooldown - dt)

    target_speed = base_speed + min(score / 450, 26)
    if nitro_active:
        target_speed += 28
    if shockwave_timer > 0:
        target_speed += 14
    speed = lerp(speed, target_speed, dt * 5.5)

    # Lateral steering & tilt
    prev_x = car_root.x
    car_root.x = lerp(car_root.x, target_x, dt * 13)
    steer_roll = (prev_x - car_root.x) * 26

    # Vertical jump physics
    if not grounded:
        vy -= 30 * dt
        car_root.y += vy * dt
        if car_root.y <= 0.65:
            car_root.y = 0.65
            vy = 0
            grounded = True

    # Barrel roll animation
    if roll_timer > 0:
        roll_timer -= dt
        car_mesh.rotation_z += roll_dir * 720 * dt
        if roll_timer <= 0:
            car_mesh.rotation_z = 0
    else:
        car_mesh.rotation_z = lerp(car_mesh.rotation_z, steer_roll, dt * 12)

    car_mesh.rotation_y = lerp(car_mesh.rotation_y, (target_x - car_root.x) * 4.2, dt * 10)
    flame_l.enabled = flame_r.enabled = nitro_active or shockwave_timer > 0
    underglow.color = color.orange if nitro_active else (color.lime if shockwave_timer > 0 else color.cyan)

    # Scroll road stripes & gantries
    for s in stripes:
        s.z -= speed * dt
        if s.z < -20:
            s.z += 150
    for g in gantries:
        g.z -= speed * dt
        if g.z < -22:
            g.z += 130

    # Boost pads
    for pad in pads[:]:
        pad.z -= speed * dt
        if abs(pad.z - car_root.z) < 4.2 and abs(pad.x - car_root.x) < 1.8 and car_root.y < 1.8:
            nitro = min(100, nitro + 30)
            shockwave_timer = 1.6
            score += 250 * combo
            shake_mag = max(shake_mag, 0.28)
            sfx_pad()
            show_pop("SHOCKWAVE PAD!", color.lime)
            pad.z += 140
        elif pad.z < -20:
            pad.z += 140

    # Traffic & takedowns
    attack_mode = nitro_active or shockwave_timer > 0 or roll_timer > 0
    for item in traffic[:]:
        e = item['e']
        e.z -= (speed - item['spd']) * dt

        dz = abs(e.z - car_root.z)
        dx = abs(e.x - car_root.x)
        hit_z = (e.scale_z * 0.5 + 2.1)
        hit_x = (e.scale_x * 0.5 + 0.95)

        if dz < hit_z and dx < hit_x and car_root.y < e.scale_y + 0.4:
            if attack_mode:
                takedowns += 1
                combo = min(8, combo + 1)
                combo_timer = 4.0
                pts = 500 * combo
                score += pts
                nitro = min(100, nitro + 22)
                shake_mag = max(shake_mag, 0.52)
                flash_overlay.color = color.rgba(1, 0.35, 0.85, 0.32)
                spawn_sparks(e.position, color.magenta, 20)
                takedown_txt.text = f"TAKEDOWNS {takedowns}"
                sfx_takedown()
                show_pop(f"TAKEDOWN +{pts}!", color.magenta)
                destroy(e)
                traffic.remove(item)
                spawn_traffic_car(random.uniform(128, 155))
                continue
            else:
                trigger_crash("WRECKED")
                return

        # Near-miss bonus
        if not item['passed'] and e.z < car_root.z - 2.5:
            item['passed'] = True
            if dx < 3.4 and near_miss_cooldown <= 0:
                near_miss_cooldown = 0.6
                combo = min(8, combo + 1)
                combo_timer = 3.5
                score += 120 * combo
                nitro = min(100, nitro + 10)
                sfx_near_miss()
                show_pop(f"NEAR MISS x{combo}", color.cyan)

        if e.z < -26:
            score += 25 * combo
            destroy(e)
            traffic.remove(item)
            spawn_traffic_car(random.uniform(128, 155))

    # Score & HUD
    score += int(speed * dt * 2.5 * combo)
    score_txt.text = f"SCORE {score}"
    speed_txt.text = f"{int(speed * 3.8)} KM/H"

    ratio = nitro / 100.0
    nitro_bar.scale_x = max(0.001, 0.74 * ratio)
    nitro_bar.x = -0.37 + nitro_bar.scale_x * 0.5
    nitro_bar.color = color.orange if nitro_active else (color.lime if ratio >= 0.66 else color.cyan)

    # Camera FOV & shake
    target_fov = 98 if nitro_active else (90 if shockwave_timer > 0 else 78)
    camera.fov = lerp(camera.fov, target_fov, dt * 6)
    shake_mag = max(0, shake_mag - dt * 1.8)
    jitter = Vec3(random.uniform(-1, 1), random.uniform(-1, 1), 0) * shake_mag * 0.35
    desired_cam = car_root.position + cam_base_offset + Vec3(0, 0, -1.6 if nitro_active else 0) + jitter
    camera.position = lerp(camera.position, desired_cam, dt * 10)
    camera.look_at(car_root.position + Vec3(0, 1.3, 14))

app.run()