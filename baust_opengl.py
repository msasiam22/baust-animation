import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import random
import sys

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Animation state
sun_y = 300.0
cloud_x = 0.0
bird_x = 0.0
night_mode = False
rain_mode = False
rain_particles = []

# Create rain particles
for i in range(200):
    rain_particles.append({
        'x': random.uniform(0, SCREEN_WIDTH),
        'y': random.uniform(0, SCREEN_HEIGHT),
        'speed': random.uniform(5, 15)
    })

# ─── OpenGL helper functions ──────────────────────────────────────────────────

def set_color(r, g, b, a=1.0):
    glColor4f(r / 255.0, g / 255.0, b / 255.0, a)

def draw_rect(x, y, w, h):
    glBegin(GL_QUADS)
    glVertex2f(x,     y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x,     y + h)
    glEnd()

def draw_circle(cx, cy, radius, segments=40):
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        glVertex2f(cx + radius * math.cos(angle),
                   cy + radius * math.sin(angle))
    glEnd()

def draw_ellipse(x, y, w, h, segments=40):
    cx = x + w / 2.0
    cy = y + h / 2.0
    rx = w / 2.0
    ry = h / 2.0
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(cx, cy)
    for i in range(segments + 1):
        angle = 2.0 * math.pi * i / segments
        glVertex2f(cx + rx * math.cos(angle),
                   cy + ry * math.sin(angle))
    glEnd()

def draw_line(x1, y1, x2, y2, width=1.0):
    glLineWidth(width)
    glBegin(GL_LINES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glEnd()

def draw_triangle(x1, y1, x2, y2, x3, y3):
    glBegin(GL_TRIANGLES)
    glVertex2f(x1, y1)
    glVertex2f(x2, y2)
    glVertex2f(x3, y3)
    glEnd()

# ─── OpenGL coordinate helper (pygame Y → OpenGL Y) ──────────────────────────

def py(y):
    """Convert pygame Y coordinate to OpenGL Y coordinate."""
    return SCREEN_HEIGHT - y

# ─── Scene drawing functions ──────────────────────────────────────────────────

def draw_sky():
    if night_mode:
        set_color(50, 50, 80)
    else:
        set_color(135, 206, 235)
    draw_rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)


def draw_sun():
    global sun_y
    sun_y -= 0.2
    if sun_y < 100:
        sun_y = 300.0

    if not night_mode:
        if rain_mode:
            set_color(150, 150, 150)
        else:
            set_color(255, 255, 100)
        draw_circle(SCREEN_WIDTH - 100, py(int(sun_y)), 50)


def draw_cloud(x, y, size):
    if rain_mode:
        set_color(200, 200, 200)
    else:
        set_color(255, 255, 255)
    oy = py(y)
    draw_ellipse(x,              oy - size,          size * 1.5, size)
    draw_ellipse(x + size * 0.5, oy - size - size * 0.3 - size * 0.8, size, size * 0.8)
    draw_ellipse(x - size * 0.3, oy - size - size * 0.2 - size * 0.8, size, size * 0.8)


def draw_ground():
    if night_mode:
        set_color(100, 80, 50)
    else:
        set_color(160, 120, 80)
    ground_top = py(SCREEN_HEIGHT - 200)   # = 200 in OpenGL
    draw_rect(0, 0, SCREEN_WIDTH, ground_top)

    if not night_mode:
        set_color(34, 139, 34)
        glLineWidth(2)
        for i in range(0, SCREEN_WIDTH, 10):
            draw_line(i, ground_top, i + 5, ground_top + 5)


def draw_tree(x, y):
    oy = py(y)
    # Trunk
    set_color(139, 69, 19)
    draw_rect(x - 15, oy, 30, 60)
    # Leaves
    set_color(34, 139, 34)
    draw_circle(x, oy + 70, 30)
    draw_circle(x - 20, oy + 55, 25)
    draw_circle(x + 20, oy + 55, 25)
    draw_circle(x, oy + 85, 25)


def draw_building(x, y, width, height, color):
    oy = py(y)
    # Main building
    set_color(*color)
    draw_rect(x, oy - height, width, height)
    # Roof
    set_color(150, 100, 50)
    draw_triangle(x, oy - height,
                  x + width // 2, oy - height + 40,
                  x + width, oy - height)
    # Windows
    if night_mode:
        set_color(50, 50, 100)
    else:
        set_color(135, 206, 235)
    for i in range(3):
        for j in range(3):
            wx = x + 20 + i * 50
            wy_py = y + 30 + j * 50   # pygame coord
            if wy_py < y + height - 30:
                woy = py(wy_py)
                draw_rect(wx, woy - 40, 30, 40)
                # Window border
                set_color(0, 0, 0)
                glLineWidth(2)
                glBegin(GL_LINE_LOOP)
                glVertex2f(wx,      woy - 40)
                glVertex2f(wx + 30, woy - 40)
                glVertex2f(wx + 30, woy)
                glVertex2f(wx,      woy)
                glEnd()
                if night_mode:
                    set_color(50, 50, 100)
                else:
                    set_color(135, 206, 235)


def draw_bird(x, y):
    oy = py(y)
    set_color(100, 100, 100)
    draw_ellipse(x, oy - 15, 30, 15)
    # Wing
    set_color(80, 80, 80)
    draw_triangle(x + 10, oy - 5,
                  x + 20, oy + 10,
                  x + 25, oy - 5)
    # Head
    set_color(100, 100, 100)
    draw_circle(x + 30, oy - 5, 8)


def draw_rain():
    set_color(200, 200, 255)
    glLineWidth(2)
    for p in rain_particles:
        draw_line(p['x'], py(p['y']), p['x'], py(p['y'] + 10))
        p['y'] += p['speed']
        if p['y'] > SCREEN_HEIGHT:
            p['y'] = 0
            p['x'] = random.uniform(0, SCREEN_WIDTH)


def draw_flower(x, y, color):
    oy = py(y)
    # Stem
    set_color(34, 139, 34)
    draw_line(x, oy, x, oy + 20, 3)
    # Petals
    set_color(*color)
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        px_ = x + 10 * math.cos(rad)
        py_ = oy + 20 + 10 * math.sin(rad)
        draw_circle(px_, py_, 6)
    # Center
    set_color(255, 255, 0)
    draw_circle(x, oy + 20, 5)


def draw_text_opengl(text, x, y, size=18):
    font = pygame.font.Font(None, size)
    surface = font.render(text, True, (255, 255, 255))
    # False = no pre-flip; we handle orientation via texture coords below
    data = pygame.image.tostring(surface, "RGBA", False)
    w, h = surface.get_size()

    tex = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0,
                 GL_RGBA, GL_UNSIGNED_BYTE, data)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    glEnable(GL_TEXTURE_2D)
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    glColor4f(1, 1, 1, 1)

    # OpenGL Y=0 is at the bottom; pygame Y=0 is at the top.
    # Position the quad so the text top sits at pygame-y.
    oy = SCREEN_HEIGHT - y - h          # bottom of text quad in OpenGL coords

    # S=0→1 left→right (no horizontal mirror)
    # T=0→1 bottom→top in OpenGL, but pygame surface row 0 is the TOP,
    # so we map T=1 to the quad bottom (pygame top) and T=0 to quad top (pygame bottom).
    glBegin(GL_QUADS)
    glTexCoord2f(0, 1); glVertex2f(x,     oy)        # bottom-left
    glTexCoord2f(1, 1); glVertex2f(x + w, oy)        # bottom-right
    glTexCoord2f(1, 0); glVertex2f(x + w, oy + h)    # top-right
    glTexCoord2f(0, 0); glVertex2f(x,     oy + h)    # top-left
    glEnd()

    glDisable(GL_TEXTURE_2D)
    glDeleteTextures([tex])

# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    global cloud_x, bird_x, night_mode, rain_mode, sun_y

    pygame.init()
    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT),
                             DOUBLEBUF | OPENGL)
    pygame.display.set_caption("BAUST Animation - OpenGL")

    # Set up 2D orthographic projection
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, SCREEN_WIDTH, 0, SCREEN_HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    clock = pygame.time.Clock()

    print("=" * 45)
    print("  BAUST Animation — OpenGL (PyOpenGL)")
    print("=" * 45)
    print("  N  →  Night mode")
    print("  D  →  Day mode")
    print("  R  →  Rain ON")
    print("  S  →  Rain OFF")
    print("  ESC → Exit")
    print("=" * 45)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN:
                if event.key == K_ESCAPE:
                    running = False
                elif event.key == K_n:
                    night_mode = True
                    print("Night mode ON")
                elif event.key == K_d:
                    night_mode = False
                    print("Day mode ON")
                elif event.key == K_r:
                    rain_mode = True
                    print("Rain mode ON")
                elif event.key == K_s:
                    rain_mode = False
                    print("Rain mode OFF")

        # Update animation values
        cloud_x += 0.5
        if cloud_x > SCREEN_WIDTH:
            cloud_x = -300.0

        bird_x += 2
        if bird_x > SCREEN_WIDTH:
            bird_x = -100.0

        # Clear screen
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # ── Draw scene ──
        draw_sky()
        draw_sun()

        draw_cloud(100 + cloud_x,           100, 80)
        draw_cloud(400 + cloud_x * 0.7,      80, 70)
        draw_cloud(700 + cloud_x * 0.5,     120, 90)
        draw_cloud(950 + cloud_x * 0.3,      90, 75)

        draw_ground()

        for tx in [100, 250, 450, 650, 850, 1000, 1150]:
            if tx < SCREEN_WIDTH - 50:
                draw_tree(tx, SCREEN_HEIGHT - 200)

        draw_building(400, SCREEN_HEIGHT - 300, 150, 250, (200, 180, 150))
        draw_building(600, SCREEN_HEIGHT - 280, 130, 230, (180, 160, 130))
        draw_building(800, SCREEN_HEIGHT - 320, 160, 270, (170, 150, 120))

        draw_bird(bird_x,       150)
        draw_bird(bird_x + 100, 130)
        draw_bird(bird_x + 200, 160)

        draw_flower(550, SCREEN_HEIGHT - 200, (255, 100, 100))
        draw_flower(580, SCREEN_HEIGHT - 195, (255, 200, 100))
        draw_flower(850, SCREEN_HEIGHT - 205, (255, 100, 100))
        draw_flower(880, SCREEN_HEIGHT - 198, (200, 100, 255))

        if rain_mode:
            draw_rain()

        draw_text_opengl(
            "Press N for Night | D for Day | R for Rain | S for Stop Rain | ESC to Exit",
            10, 10, 16
        )

        mode_parts = []
        if night_mode:
            mode_parts.append("NIGHT MODE")
        if rain_mode:
            mode_parts.append("RAIN MODE")
        if mode_parts:
            draw_text_opengl(" | ".join(mode_parts),
                             10, 30, 22)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
