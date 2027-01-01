"""
Procedural High-Detail Pro DSLR Camera Builder for Blender 5.3
Modeled closely from the user's multi-angle DSLR reference sheet.

Coordinate Convention (Blender Z-up):
  - Camera lens faces -Y (exports to +Z in Three.js with export_yup=True)
  - Photographer's RIGHT hand (deep grip, red stripe, shutter button, top LCD, card door): -X
  - Photographer's LEFT side (mode dial, HDMI/USB/Audio port doors, lens AF/MF switch): +X
  - Top (pentaprism, hot shoe): +Z (exports to +Y in Three.js)
  - Bottom (tripod socket, battery door): -Z (exports to -Y in Three.js)
  - Scale: ~10x real-world DSLR (width ~1.46m, height ~1.24m) for crisp viewport & GLB framing.
"""

import math
import os
import random
import struct
import zlib

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT_DIR = r"C:\Users\thang\Client-1"
BLEND_PATH = os.path.join(ROOT_DIR, "blender", "dslr_camera.blend")
GLB_PATH = os.path.join(ROOT_DIR, "public", "models", "dslr_camera.glb")
TEX_DIR = os.path.join(ROOT_DIR, "blender", "textures")
RENDER_DIR = os.path.join(ROOT_DIR, "blender", "renders")

os.makedirs(TEX_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(os.path.dirname(GLB_PATH), exist_ok=True)

LENS_X = 0.115
LENS_Z = -0.025
MOUNT_Y = -0.345


# ---------------------------------------------------------------------------
# Pure-Python PNG Writer & Simple Raster Drawing Helpers (No PIL required)
# ---------------------------------------------------------------------------

def write_png_rgba(path, width, height, pixels):
    """pixels: bytearray/bytes of length width*height*4 (RGBA)."""
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        start = y * stride
        raw.extend(pixels[start : start + stride])

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


class Canvas:
    def __init__(self, w, h, bg=(10, 10, 12, 255)):
        self.w = w
        self.h = h
        self.buf = bytearray(bg * (w * h))

    def set_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 4
            if len(col) == 4 and col[3] < 255:
                a = col[3] / 255.0
                ia = 1.0 - a
                self.buf[i] = int(col[0] * a + self.buf[i] * ia)
                self.buf[i + 1] = int(col[1] * a + self.buf[i + 1] * ia)
                self.buf[i + 2] = int(col[2] * a + self.buf[i + 2] * ia)
                self.buf[i + 3] = 255
            else:
                self.buf[i] = col[0]
                self.buf[i + 1] = col[1]
                self.buf[i + 2] = col[2]
                self.buf[i + 3] = 255

    def rect(self, x0, y0, x1, y1, col):
        for y in range(max(0, int(y0)), min(self.h, int(y1))):
            for x in range(max(0, int(x0)), min(self.w, int(x1))):
                self.set_px(x, y, col)

    def rect_outline(self, x0, y0, x1, y1, col, t=2):
        self.rect(x0, y0, x1, y0 + t, col)
        self.rect(x0, y1 - t, x1, y1, col)
        self.rect(x0, y0, x0 + t, y1, col)
        self.rect(x1 - t, y0, x1, y1, col)

    def circle(self, cx, cy, r, col, filled=True, t=2):
        r2 = r * r
        ri2 = (r - t) * (r - t)
        for y in range(max(0, int(cy - r - 1)), min(self.h, int(cy + r + 2))):
            for x in range(max(0, int(cx - r - 1)), min(self.w, int(cx + r + 2))):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if filled:
                    if d2 <= r2:
                        self.set_px(x, y, col)
                else:
                    if ri2 <= d2 <= r2:
                        self.set_px(x, y, col)

    def line(self, x0, y0, x1, y1, col, t=2):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(1, int(max(abs(dx), abs(dy)) * 1.5))
        ht = t / 2.0
        for s in range(steps + 1):
            u = s / steps
            px = x0 + dx * u
            py = y0 + dy * u
            if t <= 1.5:
                self.set_px(int(round(px)), int(round(py)), col)
            else:
                self.rect(px - ht, py - ht, px + ht, py + ht, col)

    def text(self, x, y, s, col, scale=3):
        for ch in s.upper():
            glyph = FONT_5X7.get(ch)
            if glyph:
                for gy, row in enumerate(glyph):
                    for gx, bit in enumerate(row):
                        if bit == "#":
                            self.rect(x + gx * scale, y + gy * scale, x + (gx + 1) * scale, y + (gy + 1) * scale, col)
            x += 6 * scale

    def save(self, path):
        write_png_rgba(path, self.w, self.h, self.buf)


FONT_5X7 = {
    "0": [" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "],
    "1": ["  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "2": [" ### ", "#   #", "    #", "  ## ", " #   ", "#    ", "#####"],
    "3": [" ### ", "#   #", "    #", " ### ", "    #", "#   #", " ### "],
    "4": ["   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "],
    "5": ["#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "],
    "6": [" ### ", "#    ", "#### ", "#   #", "#   #", "#   #", " ### "],
    "7": ["#####", "    #", "   # ", "  #  ", " #   ", " #   ", " #   "],
    "8": [" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "],
    "9": [" ### ", "#   #", "#   #", " ####", "    #", "   # ", " ##  "],
    "A": [" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"],
    "B": ["#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "],
    "C": [" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"],
    "D": ["#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "],
    "E": ["#####", "#    ", "#### ", "#    ", "#    ", "#    ", "#####"],
    "F": ["#####", "#    ", "#### ", "#    ", "#    ", "#    ", "#    "],
    "G": [" ####", "#    ", "#  ##", "#   #", "#   #", "#   #", " ####"],
    "H": ["#   #", "#   #", "#####", "#   #", "#   #", "#   #", "#   #"],
    "I": [" ### ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "],
    "L": ["#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"],
    "M": ["#   #", "## ##", "# # #", "#   #", "#   #", "#   #", "#   #"],
    "N": ["#   #", "##  #", "# # #", "#  ##", "#   #", "#   #", "#   #"],
    "O": [" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "P": ["#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "],
    "R": ["#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"],
    "S": [" ####", "#    ", " ### ", "    #", "    #", "#   #", " ### "],
    "T": ["#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "],
    "U": ["#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "],
    "V": ["#   #", "#   #", "#   #", "#   #", " # # ", " # # ", "  #  "],
    "W": ["#   #", "#   #", "#   #", "#   #", "# # #", "## ##", "#   #"],
    "/": ["    #", "   # ", "   # ", "  #  ", " #   ", " #   ", "#    "],
    ".": ["     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "],
    "-": ["     ", "     ", "     ", " ### ", "     ", "     ", "     "],
    ":": ["     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "],
    "+": ["     ", "  #  ", "  #  ", "#####", "  #  ", "  #  ", "     "],
    " ": ["     ", "     ", "     ", "     ", "     ", "     ", "     "],
}


def generate_textures():
    paths = {}

    # 1. Fine magnesium-body crinkle grain normal map (seamless 256x256)
    rng = random.Random(42)
    sz = 256
    h_metal = [[0.0] * sz for _ in range(sz)]
    for y in range(sz):
        for x in range(sz):
            h_metal[y][x] = rng.random()
    # Slight blur for fine sandblasted anodized metal feel
    hb = [[0.0] * sz for _ in range(sz)]
    for y in range(sz):
        for x in range(sz):
            s = 0.0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    s += h_metal[(y + dy) % sz][(x + dx) % sz]
            hb[y][x] = s / 9.0
    buf_m = bytearray(sz * sz * 4)
    for y in range(sz):
        for x in range(sz):
            gx = (hb[y][(x + 1) % sz] - hb[y][(x - 1) % sz]) * 2.2
            gy = (hb[(y + 1) % sz][x] - hb[(y - 1) % sz][x]) * 2.2
            nz = 1.0
            inv = 1.0 / math.sqrt(gx * gx + gy * gy + nz * nz)
            i = (y * sz + x) * 4
            buf_m[i] = int((gx * inv * 0.5 + 0.5) * 255)
            buf_m[i + 1] = int((gy * inv * 0.5 + 0.5) * 255)
            buf_m[i + 2] = int((nz * inv * 0.5 + 0.5) * 255)
            buf_m[i + 3] = 255
    p = os.path.join(TEX_DIR, "metal_normal.png")
    write_png_rgba(p, sz, sz, buf_m)
    paths["metal_normal"] = p

    # 2. Pebble rubber grip normal map (cellular voronoi-like leatherette)
    sz_g = 256
    pts = [(rng.random() * sz_g, rng.random() * sz_g) for _ in range(280)]
    h_grip = [[0.0] * sz_g for _ in range(sz_g)]
    for y in range(sz_g):
        for x in range(sz_g):
            d1 = 1e9
            d2 = 1e9
            for px, py in pts:
                dx = abs(x - px)
                if dx > sz_g * 0.5:
                    dx = sz_g - dx
                dy = abs(y - py)
                if dy > sz_g * 0.5:
                    dy = sz_g - dy
                d = math.sqrt(dx * dx + dy * dy)
                if d < d1:
                    d2 = d1
                    d1 = d
                elif d < d2:
                    d2 = d
            ridge = max(0.0, min(1.0, (d2 - d1) * 0.14))
            h_grip[y][x] = ridge
    buf_g = bytearray(sz_g * sz_g * 4)
    for y in range(sz_g):
        for x in range(sz_g):
            gx = (h_grip[y][(x + 1) % sz_g] - h_grip[y][(x - 1) % sz_g]) * 3.8
            gy = (h_grip[(y + 1) % sz_g][x] - h_grip[(y - 1) % sz_g][x]) * 3.8
            nz = 1.0
            inv = 1.0 / math.sqrt(gx * gx + gy * gy + nz * nz)
            i = (y * sz_g + x) * 4
            buf_g[i] = int((gx * inv * 0.5 + 0.5) * 255)
            buf_g[i + 1] = int((gy * inv * 0.5 + 0.5) * 255)
            buf_g[i + 2] = int((nz * inv * 0.5 + 0.5) * 255)
            buf_g[i + 3] = 255
    p = os.path.join(TEX_DIR, "grip_normal.png")
    write_png_rgba(p, sz_g, sz_g, buf_g)
    paths["grip_normal"] = p

    # 3. Top Monochrome Status LCD
    lcd = Canvas(512, 320, bg=(24, 29, 25, 255))
    lcd.rect_outline(10, 10, 502, 310, (55, 68, 56, 255), t=3)
    ink = (182, 206, 178, 255)
    dim = (92, 110, 90, 255)
    lcd.text(30, 32, "M", ink, scale=6)
    lcd.text(105, 34, "1/250", ink, scale=6)
    lcd.text(310, 34, "F2.8", ink, scale=6)
    # Exposure bar
    lcd.line(40, 128, 300, 128, dim, t=3)
    for k in range(13):
        tx = 40 + k * 21.6
        th = 16 if k % 3 == 0 else 9
        lcd.line(tx, 128 - th, tx, 128 + th, ink if k == 6 else dim, t=3)
    # ISO & RAW
    lcd.text(32, 176, "ISO", dim, scale=3)
    lcd.text(100, 168, "100", ink, scale=5)
    lcd.rect_outline(250, 168, 340, 212, ink, t=3)
    lcd.text(266, 178, "RAW", ink, scale=3)
    # Frame count
    lcd.text(362, 166, "1.4", ink, scale=5)
    lcd.text(468, 180, "K", dim, scale=3)
    # Bottom icons: battery, WB, AF
    lcd.rect_outline(34, 246, 98, 282, ink, t=3)
    lcd.rect(98, 256, 106, 272, ink)
    for b in range(4):
        lcd.rect(42 + b * 13, 254, 51 + b * 13, 274, ink)
    lcd.text(140, 252, "AF-S", ink, scale=3)
    lcd.text(245, 252, "AWB", ink, scale=3)
    lcd.text(360, 252, "FX", ink, scale=3)
    lcd.text(430, 252, "CH", dim, scale=3)
    p = os.path.join(TEX_DIR, "top_lcd.png")
    lcd.save(p)
    paths["top_lcd"] = p

    # 4. Rear Main LCD (sleek subtle dark glass viewfinder UI)
    rl = Canvas(768, 512, bg=(7, 8, 10, 255))
    gold = (196, 166, 118, 180)
    subtle = (120, 124, 130, 110)
    # Rule of thirds hairlines
    rl.line(256, 60, 256, 430, subtle, t=1)
    rl.line(512, 60, 512, 430, subtle, t=1)
    rl.line(60, 184, 708, 184, subtle, t=1)
    rl.line(60, 308, 708, 308, subtle, t=1)
    # Center AF bracket
    cx, cy = 384, 246
    for sx in (-1, 1):
        for sy in (-1, 1):
            rl.line(cx + sx * 48, cy + sy * 34, cx + sx * 24, cy + sy * 34, gold, t=2)
            rl.line(cx + sx * 48, cy + sy * 34, cx + sx * 48, cy + sy * 16, gold, t=2)
    rl.rect(cx - 2, cy - 2, cx + 2, cy + 2, gold)
    # Bottom exposure info strip
    rl.rect(0, 446, 768, 512, (12, 13, 16, 255))
    rl.line(0, 446, 768, 446, (50, 52, 58, 255), t=1)
    rl.text(44, 468, "1/250S", (230, 230, 235, 255), scale=3)
    rl.text(206, 468, "F2.8", (230, 230, 235, 255), scale=3)
    rl.text(320, 468, "ISO 100", (230, 230, 235, 255), scale=3)
    rl.text(500, 468, "AF-S", gold, scale=3)
    rl.text(628, 468, "RAW", (200, 202, 208, 255), scale=3)
    p = os.path.join(TEX_DIR, "rear_lcd.png")
    rl.save(p)
    paths["rear_lcd"] = p

    # 5. Mode Dial Top Graphic
    md = Canvas(512, 512, bg=(22, 23, 26, 255))
    md.circle(256, 256, 238, (42, 44, 48, 255), filled=False, t=4)
    md.circle(256, 256, 118, (30, 31, 35, 255), filled=True)
    md.circle(256, 256, 118, (64, 66, 72, 255), filled=False, t=2)
    labels = ["M", "A", "S", "P", "U1", "U2", "AUTO", "SCN"]
    for idx, lbl in enumerate(labels):
        ang = idx * (2 * math.pi / len(labels)) - math.pi / 2
        lx = 256 + math.cos(ang) * 176 - len(lbl) * 9
        ly = 256 + math.sin(ang) * 176 - 12
        col = (232, 232, 236, 255) if idx < 4 else (175, 178, 184, 255)
        if lbl == "AUTO":
            col = (196, 166, 118, 255)
        md.text(int(lx), int(ly), lbl, col, scale=3)
    # Fine tick marks
    for k in range(36):
        ang = k * (2 * math.pi / 36)
        r0 = 216 if k % 3 == 0 else 222
        r1 = 232
        md.line(256 + math.cos(ang) * r0, 256 + math.sin(ang) * r0, 256 + math.cos(ang) * r1, 256 + math.sin(ang) * r1, (140, 144, 150, 255), t=2)
    p = os.path.join(TEX_DIR, "mode_dial.png")
    md.save(p)
    paths["mode_dial"] = p

    # 6. Lens Distance Window
    dw = Canvas(512, 160, bg=(14, 15, 17, 255))
    dw.line(0, 80, 512, 80, (70, 72, 76, 255), t=2)
    dw.text(24, 28, "0.45", (215, 218, 222, 255), scale=3)
    dw.text(136, 28, "0.7", (215, 218, 222, 255), scale=3)
    dw.text(236, 28, "1.5", (215, 218, 222, 255), scale=3)
    dw.text(336, 28, "3", (215, 218, 222, 255), scale=3)
    dw.text(418, 28, "M", (196, 166, 118, 255), scale=3)
    dw.text(24, 102, "1.5", (160, 164, 170, 255), scale=3)
    dw.text(136, 102, "2.5", (160, 164, 170, 255), scale=3)
    dw.text(244, 102, "5", (160, 164, 170, 255), scale=3)
    dw.text(336, 102, "10", (160, 164, 170, 255), scale=3)
    dw.text(418, 102, "FT", (160, 164, 170, 255), scale=3)
    dw.line(256, 66, 256, 94, (206, 64, 52, 255), t=4)
    p = os.path.join(TEX_DIR, "lens_distance.png")
    dw.save(p)
    paths["lens_distance"] = p

    return paths


# ---------------------------------------------------------------------------
# Material Factory
# ---------------------------------------------------------------------------

def load_img(path, colorspace="sRGB"):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_materials(tex):
    mats = {}

    def new_bsdf(name):
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (500, 0)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (180, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat, nt, bsdf

    def attach_normal(nt, bsdf, path, scale=4.0, strength=0.35):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-750, -240)
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.location = (-560, -240)
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.location = (-320, -240)
        ti.image = load_img(path, "Non-Color")
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-40, -240)
        nm.inputs["Strength"].default_value = strength
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

    # Matte black magnesium alloy body
    m, nt, b = new_bsdf("Mat_Body_Metal")
    b.inputs["Base Color"].default_value = (0.044, 0.046, 0.050, 1.0)
    b.inputs["Metallic"].default_value = 0.68
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Specular IOR Level"].default_value = 0.58
    attach_normal(nt, b, tex["metal_normal"], scale=5.5, strength=0.18)
    mats["body_metal"] = m

    # Darker anodized barrel metal
    m, nt, b = new_bsdf("Mat_Lens_Metal")
    b.inputs["Base Color"].default_value = (0.030, 0.032, 0.036, 1.0)
    b.inputs["Metallic"].default_value = 0.84
    b.inputs["Roughness"].default_value = 0.30
    b.inputs["Coat Weight"].default_value = 0.18
    b.inputs["Coat Roughness"].default_value = 0.24
    attach_normal(nt, b, tex["metal_normal"], scale=6.5, strength=0.12)
    mats["lens_metal"] = m

    # Textured pebble rubber grip
    m, nt, b = new_bsdf("Mat_Rubber_Grip")
    b.inputs["Base Color"].default_value = (0.034, 0.034, 0.036, 1.0)
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Specular IOR Level"].default_value = 0.36
    attach_normal(nt, b, tex["grip_normal"], scale=6.0, strength=0.45)
    mats["rubber_grip"] = m

    # Ribbed lens rubber rings (matte dark charcoal)
    m, nt, b = new_bsdf("Mat_Lens_Rubber")
    b.inputs["Base Color"].default_value = (0.030, 0.030, 0.032, 1.0)
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.82
    b.inputs["Specular IOR Level"].default_value = 0.32
    mats["lens_rubber"] = m

    # Brushed stainless steel (mount flange, hot shoe, strap lugs)
    m, nt, b = new_bsdf("Mat_Steel_Chrome")
    b.inputs["Base Color"].default_value = (0.72, 0.73, 0.75, 1.0)
    b.inputs["Metallic"].default_value = 0.96
    b.inputs["Roughness"].default_value = 0.22
    mats["chrome"] = m

    # Gunmetal machined controls (buttons, dials, screws)
    m, nt, b = new_bsdf("Mat_Control_Metal")
    b.inputs["Base Color"].default_value = (0.11, 0.115, 0.125, 1.0)
    b.inputs["Metallic"].default_value = 0.88
    b.inputs["Roughness"].default_value = 0.30
    mats["control_metal"] = m

    # Subtle satin champagne gold accent ring (brand-harmonized pro lens badge)
    m, nt, b = new_bsdf("Mat_Champagne_Gold")
    b.inputs["Base Color"].default_value = (0.78, 0.65, 0.44, 1.0)
    b.inputs["Metallic"].default_value = 0.95
    b.inputs["Roughness"].default_value = 0.26
    mats["gold"] = m

    # Signature crimson red grip stripe
    m, nt, b = new_bsdf("Mat_Red_Accent")
    b.inputs["Base Color"].default_value = (0.62, 0.06, 0.05, 1.0)
    b.inputs["Metallic"].default_value = 0.15
    b.inputs["Roughness"].default_value = 0.36
    b.inputs["Coat Weight"].default_value = 0.35
    mats["red_accent"] = m

    # Deep dark matte optical cavity interior
    m, nt, b = new_bsdf("Mat_Interior_Black")
    b.inputs["Base Color"].default_value = (0.008, 0.008, 0.010, 1.0)
    b.inputs["Metallic"].default_value = 0.1
    b.inputs["Roughness"].default_value = 0.92
    mats["interior"] = m

    # Multi-coated front optical glass (deep emerald-violet AR glint!)
    m, nt, b = new_bsdf("Mat_Lens_Glass_Front")
    b.inputs["Base Color"].default_value = (0.06, 0.14, 0.12, 1.0)
    b.inputs["Metallic"].default_value = 0.08
    b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.62
    b.inputs["Transmission Weight"].default_value = 0.88
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    b.inputs["Coat Tint"].default_value = (0.35, 0.95, 0.68, 1.0)
    b.inputs["Alpha"].default_value = 0.65
    mats["glass_front"] = m

    # Inner optical glass element (violet-magenta AR tint for layered depth)
    m, nt, b = new_bsdf("Mat_Lens_Glass_Inner")
    b.inputs["Base Color"].default_value = (0.14, 0.08, 0.22, 1.0)
    b.inputs["Metallic"].default_value = 0.15
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["IOR"].default_value = 1.56
    b.inputs["Transmission Weight"].default_value = 0.72
    b.inputs["Coat Weight"].default_value = 0.9
    b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Coat Tint"].default_value = (0.72, 0.45, 0.98, 1.0)
    b.inputs["Alpha"].default_value = 0.82
    mats["glass_inner"] = m

    # Flash optical emitter (animated during Lens_Flash!)
    m, nt, b = new_bsdf("Mat_Flash_Emitter")
    b.inputs["Base Color"].default_value = (1.0, 0.98, 0.94, 1.0)
    b.inputs["Roughness"].default_value = 0.1
    b.inputs["Emission Color"].default_value = (1.0, 0.98, 0.92, 1.0)
    b.inputs["Emission Strength"].default_value = 0.0
    mats["flash_emitter"] = m

    # Helper for planar image-mapped screens/dials
    def img_mat(name, img_path, roughness=0.14, coat=0.85, emit=0.28):
        m, nt, b = new_bsdf(name)
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.location = (-280, 120)
        ti.image = load_img(img_path, "sRGB")
        nt.links.new(ti.outputs["Color"], b.inputs["Base Color"])
        if emit > 0:
            nt.links.new(ti.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
        b.inputs["Roughness"].default_value = roughness
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.06
        return m

    mats["top_lcd"] = img_mat("Mat_Top_LCD", tex["top_lcd"], roughness=0.18, coat=0.9, emit=0.42)
    mats["rear_lcd"] = img_mat("Mat_Rear_LCD", tex["rear_lcd"], roughness=0.08, coat=1.0, emit=0.35)
    mats["mode_dial"] = img_mat("Mat_Mode_Dial_Top", tex["mode_dial"], roughness=0.38, coat=0.15, emit=0.05)
    mats["lens_distance"] = img_mat("Mat_Lens_Distance", tex["lens_distance"], roughness=0.12, coat=0.95, emit=0.12)

    return mats


# ---------------------------------------------------------------------------
# Mesh Helper Utilities
# ---------------------------------------------------------------------------

def assign_box_uvs(bm, scale=2.0):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * scale, co.y * scale)
            elif ax >= ay and ax >= az:
                loop[uv_layer].uv = (co.y * scale, co.z * scale)
            else:
                loop[uv_layer].uv = (co.x * scale, co.z * scale)


def link_obj(name, mesh, col, mat=None, location=(0, 0, 0), rotation=(0, 0, 0)):
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    col.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    # Smooth shading safely in Blender 5.3
    n = len(mesh.polygons)
    if n > 0:
        mesh.polygons.foreach_set("use_smooth", [True] * n)
    mesh.update()
    return obj


def add_rounded_box(name, size, col, mat, location=(0, 0, 0), rotation=(0, 0, 0), bevel_width=0.05, segments=4):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    sx, sy, sz = size
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=min(bevel_width, min(size) * 0.45),
        segments=segments,
        affect="EDGES",
        clamp_overlap=True,
    )
    assign_box_uvs(bm, scale=2.2)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location, rotation)


def add_cyl_y(name, radius, depth, col, mat, location=(0, 0, 0), segs=48, bevel=0.0, bevel_segs=2):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=depth,
        matrix=Matrix.Rotation(math.pi / 2.0, 4, "X"),
    )
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=bevel_segs, affect="EDGES", clamp_overlap=True)
    assign_box_uvs(bm, scale=2.5)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location)


def add_cyl_z(name, radius, height, col, mat, location=(0, 0, 0), rotation=(0, 0, 0), segs=36, bevel=0.0):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=segs,
        radius1=radius,
        radius2=radius,
        depth=height,
    )
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    assign_box_uvs(bm, scale=2.5)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location, rotation)


def add_tube_y(name, r_outer, r_inner, depth, col, mat, location=(0, 0, 0), segs=64, bevel=0.008):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hy = depth / 2.0
    rings = []
    for rad in (r_outer, r_inner):
        for y in (-hy, hy):
            ring = []
            for i in range(segs):
                a = i * 2.0 * math.pi / segs
                ring.append(bm.verts.new((math.cos(a) * rad, y, math.sin(a) * rad)))
            rings.append(ring)
    o_f, o_b, i_f, i_b = rings
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((o_f[i], o_f[j], o_b[j], o_b[i]))
        bm.faces.new((i_b[i], i_b[j], i_f[j], i_f[i]))
        bm.faces.new((o_f[j], o_f[i], i_f[i], i_f[j]))
        bm.faces.new((o_b[i], o_b[j], i_b[j], i_b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-4]
        bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    assign_box_uvs(bm, scale=2.2)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location)


def add_ribbed_ring_y(name, r_base, r_rib, depth, rib_count, col, mat, location=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs = rib_count * 4
    hy = depth / 2.0
    r_inner = r_base - 0.028
    o_f, o_b, i_f, i_b = [], [], [], []
    for i in range(segs):
        a = i * 2.0 * math.pi / segs
        phase = i % 4
        rad = r_rib if phase in (1, 2) else r_base
        ca, sa = math.cos(a), math.sin(a)
        o_f.append(bm.verts.new((ca * rad, -hy, sa * rad)))
        o_b.append(bm.verts.new((ca * rad, hy, sa * rad)))
        i_f.append(bm.verts.new((ca * r_inner, -hy, sa * r_inner)))
        i_b.append(bm.verts.new((ca * r_inner, hy, sa * r_inner)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((o_f[i], o_f[j], o_b[j], o_b[i]))
        bm.faces.new((i_b[i], i_b[j], i_f[j], i_f[i]))
        bm.faces.new((o_f[j], o_f[i], i_f[i], i_f[j]))
        bm.faces.new((o_b[i], o_b[j], i_b[j], i_b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location)


def add_uv_plane(name, w, h, col, mat, location=(0, 0, 0), rotation=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw, hh = w / 2.0, h / 2.0
    v0 = bm.verts.new((-hw, -hh, 0))
    v1 = bm.verts.new((hw, -hh, 0))
    v2 = bm.verts.new((hw, hh, 0))
    v3 = bm.verts.new((-hw, hh, 0))
    f = bm.faces.new((v0, v1, v2, v3))
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location, rotation)


def add_uv_disc_z(name, radius, col, mat, location=(0, 0, 0), rotation=(0, 0, 0), segs=48):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    verts = []
    for i in range(segs):
        a = i * 2.0 * math.pi / segs
        verts.append(bm.verts.new((math.cos(a) * radius, math.sin(a) * radius, 0.0)))
    f = bm.faces.new(verts)
    for loop in f.loops:
        co = loop.vert.co
        loop[uv_layer].uv = (0.5 + co.x / (2.0 * radius), 0.5 + co.y / (2.0 * radius))
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat, location, rotation)


def add_spherical_lens_element(name, radius, sag, y_center, col, mat, facing=-1, segs_u=56, segs_v=14):
    """Curved spherical meniscus/convex glass element along Y axis."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    # Center vertex
    c_vert = bm.verts.new((LENS_X, y_center + facing * sag, LENS_Z))
    rings = []
    for iv in range(1, segs_v + 1):
        t = iv / segs_v
        r = radius * t
        z_curve = sag * (1.0 - t * t)
        ring = []
        for iu in range(segs_u):
            a = iu * 2.0 * math.pi / segs_u
            ring.append(bm.verts.new((LENS_X + math.cos(a) * r, y_center + facing * z_curve, LENS_Z + math.sin(a) * r)))
        rings.append(ring)
    for iu in range(segs_u):
        ju = (iu + 1) % segs_u
        bm.faces.new((c_vert, rings[0][ju], rings[0][iu]) if facing < 0 else (c_vert, rings[0][iu], rings[0][ju]))
    for iv in range(segs_v - 1):
        r0, r1 = rings[iv], rings[iv + 1]
        for iu in range(segs_u):
            ju = (iu + 1) % segs_u
            bm.faces.new((r0[iu], r0[ju], r1[ju], r1[iu]) if facing < 0 else (r0[ju], r0[iu], r1[iu], r1[ju]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    return link_obj(name, mesh, col, mat)


# ---------------------------------------------------------------------------
# Camera Assembly
# ---------------------------------------------------------------------------

def build_camera():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.fps = 30

    col_root = bpy.data.collections.new("DSLR_Camera")
    col_body = bpy.data.collections.new("Camera_Body")
    col_controls = bpy.data.collections.new("Camera_Controls")
    col_lens = bpy.data.collections.new("Camera_Lens")
    col_studio = bpy.data.collections.new("Studio_Rig")
    scene.collection.children.link(col_root)
    for c in (col_body, col_controls, col_lens):
        col_root.children.link(c)
    scene.collection.children.link(col_studio)

    tex = generate_textures()
    mats = make_materials(tex)

    # Parent empty for clean global rotation/approach animations
    rig_root = bpy.data.objects.new("Camera_Rig_Root", None)
    rig_root.empty_display_type = "ARROWS"
    rig_root.empty_display_size = 0.4
    col_root.objects.link(rig_root)

    def parent_all(objs, parent):
        for o in objs:
            o.parent = parent

    body_parts = []
    ctrl_parts = []
    lens_parts = []

    # ---- 1. Main Magnesium Chassis ----
    chassis = add_rounded_box(
        "Body_Chassis",
        size=(1.44, 0.58, 0.94),
        col=col_body,
        mat=mats["body_metal"],
        location=(0.0, 0.0, -0.02),
        bevel_width=0.075,
        segments=5,
    )
    body_parts.append(chassis)

    # Sculpted lower chassis lip / base plate
    base_plate = add_rounded_box(
        "Body_BasePlate",
        size=(1.36, 0.54, 0.08),
        col=col_body,
        mat=mats["body_metal"],
        location=(0.0, 0.01, -0.47),
        bevel_width=0.022,
        segments=3,
    )
    body_parts.append(base_plate)

    # Subtle leatherette skin wrapping left & rear chassis panels
    left_wrap = add_rounded_box(
        "Body_Rubber_LeftWrap",
        size=(0.12, 0.50, 0.72),
        col=col_body,
        mat=mats["rubber_grip"],
        location=(0.68, 0.01, -0.06),
        bevel_width=0.04,
        segments=4,
    )
    body_parts.append(left_wrap)

    # Rear thumb rest leatherette
    rear_thumb = add_rounded_box(
        "Body_Rubber_ThumbRest",
        size=(0.30, 0.14, 0.56),
        col=col_body,
        mat=mats["rubber_grip"],
        location=(-0.55, 0.25, -0.08),
        bevel_width=0.045,
        segments=4,
    )
    body_parts.append(rear_thumb)

    # ---- 2. Ergonomic Deep Right Grip (-X side) ----
    grip_core = add_rounded_box(
        "Body_Grip_Core",
        size=(0.38, 0.56, 0.88),
        col=col_body,
        mat=mats["rubber_grip"],
        location=(-0.555, -0.34, -0.05),
        rotation=(0.0, 0.0, -0.05),
        bevel_width=0.125,
        segments=7,
    )
    body_parts.append(grip_core)

    # Upper grip shoulder deck (metal housing blending into body, pushed forward cleanly past LCD)
    grip_shoulder = add_rounded_box(
        "Body_Grip_Shoulder",
        size=(0.38, 0.40, 0.22),
        col=col_body,
        mat=mats["body_metal"],
        location=(-0.55, -0.33, 0.345),
        rotation=(0.24, 0.0, -0.05),
        bevel_width=0.075,
        segments=6,
    )
    body_parts.append(grip_shoulder)

    # Signature curved red accent stripe tucked snugly into the front grip recess
    red_stripe = add_rounded_box(
        "Grip_RedStripe",
        size=(0.20, 0.032, 0.020),
        col=col_body,
        mat=mats["red_accent"],
        location=(-0.555, -0.585, 0.215),
        rotation=(0.06, 0.05, -0.05),
        bevel_width=0.008,
        segments=3,
    )
    body_parts.append(red_stripe)

    # Sculpted outer grip curve for right side view silhouette
    grip_side_bulge = add_rounded_box(
        "Body_Grip_SideWrap",
        size=(0.14, 0.42, 0.70),
        col=col_body,
        mat=mats["rubber_grip"],
        location=(-0.675, -0.29, -0.08),
        bevel_width=0.058,
        segments=5,
    )
    body_parts.append(grip_side_bulge)

    # ---- 3. Pentaprism Hump (Centered above lens axis X=0.115) ----
    # Custom lofted prism profile matching pro DSLR tapered nose
    mesh_p = bpy.data.meshes.new("Body_Pentaprism")
    bm = bmesh.new()
    prof = [
        # (y, half_width, z_bottom, z_top)
        (-0.34, 0.22, 0.38, 0.58),
        (-0.24, 0.28, 0.38, 0.74),
        (-0.08, 0.32, 0.38, 0.80),
        (0.14, 0.31, 0.38, 0.78),
        (0.28, 0.26, 0.38, 0.70),
    ]
    rings = []
    for y, hw, zb, zt in prof:
        r = [
            bm.verts.new((LENS_X - hw, y, zb)),
            bm.verts.new((LENS_X - hw * 0.76, y, zt - 0.03)),
            bm.verts.new((LENS_X - hw * 0.38, y, zt)),
            bm.verts.new((LENS_X + hw * 0.38, y, zt)),
            bm.verts.new((LENS_X + hw * 0.76, y, zt - 0.03)),
            bm.verts.new((LENS_X + hw, y, zb)),
        ]
        rings.append(r)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(len(r0)):
            j = (i + 1) % len(r0)
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.036, segments=5, affect="EDGES", clamp_overlap=True)
    assign_box_uvs(bm, scale=2.2)
    bm.to_mesh(mesh_p)
    bm.free()
    pentaprism = link_obj("Body_Pentaprism", mesh_p, col_body, mats["body_metal"])
    body_parts.append(pentaprism)

    # Left & Right Shoulder Bridges
    l_shoulder = add_rounded_box(
        "Body_Shoulder_Left",
        size=(0.36, 0.44, 0.14),
        col=col_body,
        mat=mats["body_metal"],
        location=(0.50, -0.02, 0.44),
        rotation=(0.06, -0.10, 0.0),
        bevel_width=0.04,
        segments=4,
    )
    body_parts.append(l_shoulder)

    # ---- 4. Hot Shoe on Top of Pentaprism ----
    hs_base = add_rounded_box("HotShoe_Base", (0.21, 0.22, 0.035), col_controls, mats["interior"], (LENS_X, 0.04, 0.805), bevel_width=0.008)
    hs_plate = add_rounded_box("HotShoe_Plate", (0.19, 0.20, 0.014), col_controls, mats["chrome"], (LENS_X, 0.04, 0.822), bevel_width=0.003)
    hs_rail_l = add_rounded_box("HotShoe_Rail_L", (0.026, 0.19, 0.028), col_controls, mats["chrome"], (LENS_X - 0.095, 0.04, 0.836), bevel_width=0.004)
    hs_rail_r = add_rounded_box("HotShoe_Rail_R", (0.026, 0.19, 0.028), col_controls, mats["chrome"], (LENS_X + 0.095, 0.04, 0.836), bevel_width=0.004)
    hs_lip_l = add_rounded_box("HotShoe_Lip_L", (0.042, 0.18, 0.010), col_controls, mats["chrome"], (LENS_X - 0.082, 0.04, 0.850), bevel_width=0.002)
    hs_lip_r = add_rounded_box("HotShoe_Lip_R", (0.042, 0.18, 0.010), col_controls, mats["chrome"], (LENS_X + 0.082, 0.04, 0.850), bevel_width=0.002)
    hs_pin = add_cyl_z("HotShoe_SyncPin", 0.016, 0.010, col_controls, mats["gold"], (LENS_X, 0.03, 0.830), segs=20)
    ctrl_parts.extend([hs_base, hs_plate, hs_rail_l, hs_rail_r, hs_lip_l, hs_lip_r, hs_pin])

    # ---- 5. Top Status LCD (-X shoulder) ----
    tlcd_bezel = add_rounded_box(
        "Top_LCD_Bezel",
        size=(0.35, 0.22, 0.036),
        col=col_controls,
        mat=mats["interior"],
        location=(-0.445, 0.02, 0.468),
        rotation=(0.0, 0.0, 0.0),
        bevel_width=0.012,
    )
    tlcd_screen = add_uv_plane(
        "Top_LCD_Screen",
        w=0.305,
        h=0.185,
        col=col_controls,
        mat=mats["top_lcd"],
        location=(-0.445, 0.02, 0.490),
        rotation=(0.0, 0.0, 0.0),
    )
    ctrl_parts.extend([tlcd_bezel, tlcd_screen])

    # ---- 6. Shutter Button & Power Ring (Hero Clickable Control!) ----
    shutter_deck_rot = (0.48, 0.0, -0.06)
    power_ring = add_cyl_z(
        "Power_Switch_Ring",
        radius=0.082,
        height=0.036,
        col=col_controls,
        mat=mats["control_metal"],
        location=(-0.555, -0.455, 0.415),
        rotation=shutter_deck_rot,
        segs=36,
        bevel=0.005,
    )
    shutter_btn = add_cyl_z(
        "Shutter_Button",
        radius=0.056,
        height=0.052,
        col=col_controls,
        mat=mats["chrome"],
        location=(-0.555, -0.472, 0.440),
        rotation=shutter_deck_rot,
        segs=36,
        bevel=0.008,
    )
    # Small shutter collar detail ring
    shutter_rim = add_cyl_z(
        "Shutter_Button_Ring",
        radius=0.066,
        height=0.018,
        col=col_controls,
        mat=mats["gold"],
        location=(-0.555, -0.464, 0.432),
        rotation=shutter_deck_rot,
        segs=36,
        bevel=0.002,
    )
    # Small secondary top buttons near shutter (ISO, ExpComp, Record)
    for idx, (bx, by, bz, r, m_key) in enumerate([
        (-0.455, -0.355, 0.452, 0.026, "control_metal"),
        (-0.395, -0.320, 0.460, 0.026, "control_metal"),
        (-0.505, -0.310, 0.455, 0.024, "red_accent"),
    ]):
        b = add_cyl_z(f"Top_Button_{idx+1}", r, 0.028, col_controls, mats[m_key], (bx, by, bz), (0.30, 0.0, 0.0), segs=24, bevel=0.003)
        ctrl_parts.append(b)
    ctrl_parts.extend([power_ring, shutter_rim, shutter_btn])

    # ---- 7. Front & Rear Command Dials ----
    dial_front = add_cyl_z("Dial_Front", 0.068, 0.036, col_controls, mats["rubber_grip"], (-0.555, -0.575, 0.275), (math.pi / 2.0 + 0.12, 0.0, -0.05), segs=32, bevel=0.004)
    dial_rear = add_cyl_z("Dial_Rear", 0.068, 0.038, col_controls, mats["rubber_grip"], (-0.515, 0.245, 0.345), (math.pi / 2.0 - 0.10, 0.0, 0.0), segs=32, bevel=0.004)
    ctrl_parts.extend([dial_front, dial_rear])

    # ---- 8. Mode Dial Stack (+X shoulder) ----
    drive_ring = add_cyl_z("Drive_Mode_Ring", 0.155, 0.048, col_controls, mats["control_metal"], (0.52, 0.01, 0.505), (0.0, 0.0, 0.0), segs=40, bevel=0.005)
    mode_dial = add_cyl_z("Mode_Dial", 0.125, 0.082, col_controls, mats["rubber_grip"], (0.52, 0.01, 0.555), (0.0, 0.0, 0.0), segs=44, bevel=0.006)
    mode_dial_top = add_uv_disc_z("Mode_Dial_Top", 0.118, col_controls, mats["mode_dial"], (0.52, 0.01, 0.600), (0.0, 0.0, 0.0), segs=44)
    mode_lock = add_cyl_z("Mode_Dial_Lock", 0.030, 0.024, col_controls, mats["chrome"], (0.52, 0.01, 0.610), (0.0, 0.0, 0.0), segs=24, bevel=0.004)
    ctrl_parts.extend([drive_ring, mode_dial, mode_dial_top, mode_lock])

    # ---- 9. Rear Viewfinder, Eyecup & Main LCD ----
    vf_housing = add_rounded_box("Viewfinder_Housing", (0.34, 0.18, 0.26), col_body, mats["body_metal"], (LENS_X, 0.30, 0.56), bevel_width=0.038, segments=4)
    vf_eyecup = add_rounded_box("Viewfinder_Eyecup", (0.29, 0.09, 0.24), col_controls, mats["rubber_grip"], (LENS_X, 0.38, 0.56), bevel_width=0.042, segments=4)
    vf_recess = add_rounded_box("Viewfinder_Recess", (0.17, 0.06, 0.14), col_controls, mats["interior"], (LENS_X, 0.398, 0.56), bevel_width=0.015)
    vf_glass = add_rounded_box("Viewfinder_Glass", (0.145, 0.018, 0.118), col_controls, mats["glass_front"], (LENS_X, 0.415, 0.56), bevel_width=0.005)
    vf_diopter = add_cyl_z("Viewfinder_Diopter", 0.028, 0.045, col_controls, mats["rubber_grip"], (LENS_X - 0.175, 0.335, 0.56), (0.0, math.pi / 2.0, 0.0), segs=20, bevel=0.003)
    ctrl_parts.extend([vf_housing, vf_eyecup, vf_recess, vf_glass, vf_diopter])

    # Rear Main LCD (3.2" tilting bezel + screen)
    rlcd_bezel = add_rounded_box("Rear_LCD_Bezel", (0.76, 0.052, 0.54), col_controls, mats["interior"], (0.08, 0.295, -0.06), bevel_width=0.020, segments=3)
    rlcd_screen = add_uv_plane("Rear_LCD_Screen", 0.67, 0.45, col_controls, mats["rear_lcd"], (0.08, 0.323, -0.06), (math.pi / 2.0, 0.0, math.pi))
    ctrl_parts.extend([rlcd_bezel, rlcd_screen])

    # Rear left vertical button column (+X side on back view)
    for idx, bz in enumerate([0.22, 0.09, -0.04, -0.17, -0.30]):
        btn = add_cyl_y(f"Rear_LeftBtn_{idx+1}", 0.032, 0.032, col_controls, mats["control_metal"], (0.58, 0.298, bz), segs=24, bevel=0.004)
        ctrl_parts.append(btn)

    # Rear right thumb controls: AF-ON, Joystick, D-pad/OK Multi-selector
    af_on = add_cyl_y("Rear_AF_ON", 0.040, 0.036, col_controls, mats["control_metal"], (-0.42, 0.305, 0.25), segs=24, bevel=0.005)
    joystick = add_cyl_y("Rear_Joystick", 0.030, 0.052, col_controls, mats["rubber_grip"], (-0.40, 0.312, 0.12), segs=20, bevel=0.006)
    dpad_ring = add_tube_y("Rear_DPad_Ring", 0.115, 0.062, 0.036, col_controls, mats["control_metal"], (-0.47, 0.315, -0.15), segs=40, bevel=0.005)
    dpad_ok = add_cyl_y("Rear_DPad_OK", 0.050, 0.044, col_controls, mats["body_metal"], (-0.47, 0.318, -0.15), segs=32, bevel=0.006)
    ctrl_parts.extend([af_on, joystick, dpad_ring, dpad_ok])

    # ---- 10. Side Port Doors (+X left side) & Memory Card Door (-X right side) ----
    for idx, (py, pz, h, label) in enumerate([
        (-0.08, 0.12, 0.18, "Port_Door_USB"),
        (0.08, -0.05, 0.20, "Port_Door_HDMI"),
        (-0.08, -0.22, 0.18, "Port_Door_Audio"),
    ]):
        door = add_rounded_box(label, (0.042, 0.17, h), col_controls, mats["rubber_grip"], (0.72, py, pz), bevel_width=0.012, segments=3)
        ctrl_parts.append(door)

    card_door = add_rounded_box("Card_Slot_Door", (0.038, 0.28, 0.56), col_controls, mats["rubber_grip"], (-0.75, -0.06, -0.06), bevel_width=0.014, segments=3)
    ctrl_parts.append(card_door)

    # ---- 11. Front Details: Strap Lugs, AF Lamp, Fn Buttons, Release ----
    for side, sx in (("Left", 0.74), ("Right", -0.74)):
        lug = add_cyl_z(f"Strap_Lug_{side}", 0.046, 0.075, col_controls, mats["chrome"], (sx, -0.04, 0.34), (0.0, math.pi / 2.0, 0.0), segs=24, bevel=0.004)
        ctrl_parts.append(lug)
        mesh_r = bpy.data.meshes.new(f"Strap_Ring_{side}")
        bm = bmesh.new()
        segs_t = 28
        R, r = 0.062, 0.011
        rings_t = []
        for i in range(segs_t):
            a = i * 2.0 * math.pi / segs_t
            cx_t, cz_t = math.cos(a) * R, math.sin(a) * R
            ring = []
            for j in range(10):
                b = j * 2.0 * math.pi / 10
                vx = sx + (0.045 if side == "Left" else -0.045) + math.cos(b) * r
                vy = -0.04 + (math.cos(a) * (r * math.sin(b))) + cx_t * 0.45
                vz = 0.31 + cz_t * 0.9 + math.sin(a) * (r * math.sin(b))
                ring.append(bm.verts.new((vx, vy, vz)))
            rings_t.append(ring)
        for i in range(segs_t):
            i2 = (i + 1) % segs_t
            for j in range(10):
                j2 = (j + 1) % 10
                bm.faces.new((rings_t[i][j], rings_t[i2][j], rings_t[i2][j2], rings_t[i][j2]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh_r)
        bm.free()
        ctrl_parts.append(link_obj(f"Strap_Ring_{side}", mesh_r, col_controls, mats["chrome"]))

    # Fn1 / Fn2 & Lens Release buttons on front
    fn1 = add_cyl_y("Front_Fn1", 0.032, 0.032, col_controls, mats["control_metal"], (-0.31, -0.305, -0.04), segs=24, bevel=0.004)
    fn2 = add_cyl_y("Front_Fn2", 0.032, 0.032, col_controls, mats["control_metal"], (-0.31, -0.305, -0.17), segs=24, bevel=0.004)
    lens_rel = add_cyl_y("Front_Lens_Release", 0.040, 0.038, col_controls, mats["control_metal"], (0.56, -0.305, -0.10), segs=24, bevel=0.005)
    af_lamp = add_cyl_y("AF_Assist_Lamp", 0.030, 0.025, col_controls, mats["glass_front"], (-0.37, -0.305, 0.25), segs=24, bevel=0.005)
    ctrl_parts.extend([fn1, fn2, lens_rel, af_lamp])

    # ---- 12. Bottom Details: Tripod Socket & Battery Door ----
    tripod_flange = add_cyl_z("Tripod_Socket_Flange", 0.088, 0.018, col_controls, mats["chrome"], (LENS_X, -0.02, -0.508), segs=32, bevel=0.003)
    tripod_bore = add_cyl_z("Tripod_Socket_Bore", 0.044, 0.024, col_controls, mats["interior"], (LENS_X, -0.02, -0.506), segs=24)
    battery_door = add_rounded_box("Battery_Door", (0.34, 0.28, 0.024), col_controls, mats["body_metal"], (-0.55, -0.30, -0.504), bevel_width=0.008)
    battery_latch = add_rounded_box("Battery_Latch", (0.06, 0.04, 0.026), col_controls, mats["control_metal"], (-0.43, -0.30, -0.512), bevel_width=0.004)
    ctrl_parts.extend([tripod_flange, tripod_bore, battery_door, battery_latch])

    # ---- 13. Hero Professional Lens Assembly ----
    # Bayonet stainless steel mount flange
    mount_ring = add_tube_y("Lens_Mount_Ring", 0.415, 0.310, 0.045, col_lens, mats["chrome"], (LENS_X, MOUNT_Y + 0.03, LENS_Z), segs=64, bevel=0.006)
    lens_parts.append(mount_ring)
    # Alignment dot on mount
    mount_dot = add_cyl_z("Lens_Mount_Dot", 0.014, 0.012, col_lens, mats["gold"], (LENS_X, MOUNT_Y - 0.02, LENS_Z + 0.418), segs=16)
    lens_parts.append(mount_dot)

    # Multi-stepped machined barrel segments
    barrel_rear = add_tube_y("Lens_Barrel_Rear", 0.418, 0.320, 0.14, col_lens, mats["lens_metal"], (LENS_X, -0.435, LENS_Z), segs=64, bevel=0.008)
    barrel_mid = add_tube_y("Lens_Barrel_Mid", 0.440, 0.335, 0.30, col_lens, mats["lens_metal"], (LENS_X, -0.655, LENS_Z), segs=64, bevel=0.009)
    # Fine champagne-gold accent trim band (subtle luxury pro-lens signature)
    gold_band = add_tube_y("Lens_Gold_Band", 0.444, 0.418, 0.020, col_lens, mats["gold"], (LENS_X, -0.808, LENS_Z), segs=64, bevel=0.003)
    barrel_front = add_tube_y("Lens_Barrel_Front", 0.456, 0.355, 0.44, col_lens, mats["lens_metal"], (LENS_X, -1.035, LENS_Z), segs=64, bevel=0.010)
    # Front protective lip & filter thread rings
    front_lip = add_tube_y("Lens_Front_Lip", 0.462, 0.382, 0.10, col_lens, mats["lens_metal"], (LENS_X, -1.295, LENS_Z), segs=64, bevel=0.009)
    front_baffle = add_tube_y("Lens_Front_Baffle", 0.384, 0.328, 0.12, col_lens, mats["interior"], (LENS_X, -1.245, LENS_Z), segs=64, bevel=0.004)
    # Subtle stepped inner baffle rings inside optical cavity
    inner_baffle_1 = add_tube_y("Lens_Inner_Baffle_1", 0.338, 0.278, 0.18, col_lens, mats["interior"], (LENS_X, -1.08, LENS_Z), segs=48, bevel=0.002)
    inner_baffle_2 = add_tube_y("Lens_Inner_Baffle_2", 0.285, 0.215, 0.16, col_lens, mats["interior"], (LENS_X, -0.86, LENS_Z), segs=48, bevel=0.002)
    lens_parts.extend([barrel_rear, barrel_mid, gold_band, barrel_front, front_lip, front_baffle, inner_baffle_1, inner_baffle_2])

    # Modeled ribbed rubber Zoom & Focus rings (fine authentic pro-lens micro-ribs!)
    zoom_ring = add_ribbed_ring_y("Lens_Zoom_Ring", 0.443, 0.453, 0.20, 84, col_lens, mats["lens_rubber"], (LENS_X, -0.605, LENS_Z))
    focus_ring = add_ribbed_ring_y("Lens_Focus_Ring", 0.459, 0.468, 0.25, 96, col_lens, mats["lens_rubber"], (LENS_X, -1.055, LENS_Z))
    lens_parts.extend([zoom_ring, focus_ring])

    # Top Distance Scale Window
    dist_bezel = add_rounded_box("Lens_Distance_Bezel", (0.28, 0.115, 0.030), col_lens, mats["interior"], (LENS_X, -0.845, LENS_Z + 0.446), bevel_width=0.006)
    dist_scale = add_uv_plane("Lens_Distance_Scale", 0.24, 0.075, col_lens, mats["lens_distance"], (LENS_X, -0.845, LENS_Z + 0.462), (0.0, 0.0, 0.0))
    lens_parts.extend([dist_bezel, dist_scale])

    # Side AF/MF & VR Switch Block (+X side)
    sw_plate = add_rounded_box("Lens_Switch_Plate", (0.045, 0.26, 0.17), col_lens, mats["lens_metal"], (LENS_X + 0.442, -0.78, LENS_Z + 0.02), bevel_width=0.010)
    sw_toggle_1 = add_rounded_box("Lens_Switch_AF", (0.030, 0.055, 0.038), col_lens, mats["control_metal"], (LENS_X + 0.466, -0.72, LENS_Z + 0.05), bevel_width=0.006)
    sw_toggle_2 = add_rounded_box("Lens_Switch_VR", (0.030, 0.055, 0.038), col_lens, mats["control_metal"], (LENS_X + 0.466, -0.84, LENS_Z - 0.01), bevel_width=0.006)
    lens_parts.extend([sw_plate, sw_toggle_1, sw_toggle_2])

    # Optical Backplate Cavity
    back_cavity = add_cyl_y("Lens_Optical_Back", 0.27, 0.04, col_lens, mats["interior"], (LENS_X, -0.68, LENS_Z), segs=36)
    lens_parts.append(back_cavity)

    # 9-Blade Iris Aperture inside lens
    aperture_root = bpy.data.objects.new("Lens_Aperture_Group", None)
    aperture_root.location = (LENS_X, -0.94, LENS_Z)
    col_lens.objects.link(aperture_root)
    aperture_blades = []
    for i in range(9):
        a = i * (2.0 * math.pi / 9.0)
        blade = add_rounded_box(f"Aperture_Blade_{i+1}", (0.16, 0.012, 0.22), col_lens, mats["interior"], (0, 0, 0), bevel_width=0.002)
        blade.location = (math.cos(a) * 0.23, 0.0, math.sin(a) * 0.23)
        blade.rotation_euler = (0.0, a + 0.42, 0.0)
        blade.parent = aperture_root
        aperture_blades.append(blade)
    lens_parts.append(aperture_root)

    # Multi-Element Optical Glass (convex front + concave inner for realistic reflections!)
    glass_inner = add_spherical_lens_element("Lens_Glass_Inner", 0.305, 0.068, -1.07, col_lens, mats["glass_inner"], facing=-1, segs_u=48, segs_v=10)
    glass_front = add_spherical_lens_element("Lens_Glass_Front", 0.365, 0.112, -1.195, col_lens, mats["glass_front"], facing=-1, segs_u=64, segs_v=14)
    lens_parts.extend([glass_inner, glass_front])

    # Flash Emitter Core (glows inside lens ring & triggers animated burst!)
    flash_core = add_tube_y("Lens_Flash_Emitter", 0.325, 0.255, 0.025, col_lens, mats["flash_emitter"], (LENS_X, -1.215, LENS_Z), segs=48, bevel=0.004)
    flash_core.scale = (0.001, 0.001, 0.001)
    lens_parts.append(flash_core)

    # Parent all parts cleanly to Camera_Rig_Root
    parent_all(body_parts + ctrl_parts + [o for o in lens_parts if o.parent is None], rig_root)

    # -----------------------------------------------------------------------
    # Keyframed Animations (3 distinct Actions stored on NLA / Actions)
    # -----------------------------------------------------------------------
    def create_action(name):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        return act

    def ensure_anim(obj):
        if obj.animation_data is None:
            obj.animation_data_create()

    # Action 1: Camera_Idle_Rotate (smooth 180-frame cinematic loop)
    act_idle = create_action("Camera_Idle_Rotate")
    ensure_anim(rig_root)
    rig_root.animation_data.action = act_idle
    rig_root.rotation_mode = "XYZ"
    idle_keys = [
        (1, (0.06, 0.0, -0.30), (0.0, 0.0, 0.0)),
        (60, (0.02, 0.02, 0.06), (0.0, -0.06, 0.03)),
        (120, (0.08, -0.015, 0.34), (0.0, 0.02, -0.02)),
        (180, (0.06, 0.0, -0.30), (0.0, 0.0, 0.0)),
    ]
    for f, rot, loc in idle_keys:
        rig_root.rotation_euler = rot
        rig_root.location = loc
        rig_root.keyframe_insert(data_path="rotation_euler", frame=f)
        rig_root.keyframe_insert(data_path="location", frame=f)
    # Push onto NLA
    tr = rig_root.animation_data.nla_tracks.new()
    tr.name = "Camera_Idle_Rotate"
    tr.strips.new("Camera_Idle_Rotate", 1, act_idle)
    tr.mute = True

    # Action 2: Camera_Approach (90 frames toward viewer, lens becomes focus)
    act_app = create_action("Camera_Approach")
    rig_root.animation_data.action = act_app
    for f, rot, loc in [
        (1, (0.08, 0.0, -0.32), (0.0, 0.85, -0.05)),
        (90, (0.01, 0.0, 0.0), (0.0, -0.35, 0.0)),
    ]:
        rig_root.rotation_euler = rot
        rig_root.location = loc
        rig_root.keyframe_insert(data_path="rotation_euler", frame=f)
        rig_root.keyframe_insert(data_path="location", frame=f)
    tr2 = rig_root.animation_data.nla_tracks.new()
    tr2.name = "Camera_Approach"
    tr2.strips.new("Camera_Approach", 1, act_app)
    tr2.mute = True

    # Action 3: Shutter_Press (crisp physical button depression + spring return)
    act_shutter = create_action("Shutter_Press")
    ensure_anim(shutter_btn)
    shutter_btn.animation_data.action = act_shutter
    base_loc = Vector(shutter_btn.location)
    # Local depression vector matching shutter deck tilt
    press_vec = Euler(shutter_deck_rot, "XYZ").to_matrix() @ Vector((0.0, 0.0, -0.026))
    for f, factor in [(1, 0.0), (4, 1.0), (7, 1.0), (14, 0.0)]:
        shutter_btn.location = base_loc + press_vec * factor
        shutter_btn.keyframe_insert(data_path="location", frame=f)
    tr3 = shutter_btn.animation_data.nla_tracks.new()
    tr3.name = "Shutter_Press"
    tr3.strips.new("Shutter_Press", 1, act_shutter)
    tr3.mute = True

    # Action 4: Lens_Flash (flash emitter pulse + material emission keyframe)
    act_flash = create_action("Lens_Flash")
    ensure_anim(flash_core)
    flash_core.animation_data.action = act_flash
    for f, sc in [(1, 0.001), (3, 1.05), (6, 0.92), (16, 0.001)]:
        flash_core.scale = (sc, sc, sc)
        flash_core.keyframe_insert(data_path="scale", frame=f)
    tr4 = flash_core.animation_data.nla_tracks.new()
    tr4.name = "Lens_Flash"
    tr4.strips.new("Lens_Flash", 1, act_flash)
    tr4.mute = True

    # Animate material Emission Strength in Blender .blend too
    bsdf_flash = mats["flash_emitter"].node_tree.nodes.get("Principled BSDF")
    if bsdf_flash:
        emit_in = bsdf_flash.inputs["Emission Strength"]
        for f, val in [(1, 0.0), (3, 45.0), (6, 18.0), (16, 0.0)]:
            emit_in.default_value = val
            emit_in.keyframe_insert(data_path="default_value", frame=f)

    # Reset rest pose at origin for clean GLB export
    rig_root.animation_data.action = None
    rig_root.location = (0.0, 0.0, 0.0)
    rig_root.rotation_euler = (0.0, 0.0, 0.0)
    shutter_btn.animation_data.action = None
    shutter_btn.location = base_loc
    flash_core.animation_data.action = None
    flash_core.scale = (0.001, 0.001, 0.001)

    # -----------------------------------------------------------------------
    # Dark Cinematic Studio Lighting & Render Camera (for Blender & Verification)
    # -----------------------------------------------------------------------
    world = bpy.data.worlds.new("Studio_Dark")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.015, 0.016, 0.020, 1.0)
        bg.inputs["Strength"].default_value = 1.0

    def add_area_light(name, loc, target, energy, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        direction = Vector(target) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        col_studio.objects.link(lo)
        return lo

    add_area_light("Key_Light", (-2.6, -3.2, 2.2), (0, -0.3, 0), 120.0, 2.4, (1.0, 0.96, 0.90))
    add_area_light("Rim_Light_Left", (3.2, 1.4, 2.0), (0, -0.2, 0.1), 165.0, 1.8, (0.86, 0.92, 1.0))
    add_area_light("Rim_Light_Top", (0.2, 0.8, 3.4), (0, -0.2, 0.2), 110.0, 2.6, (1.0, 0.95, 0.86))
    add_area_light("Fill_Light_Low", (2.4, -2.8, -0.8), (0, -0.3, -0.1), 38.0, 2.6, (0.90, 0.92, 1.0))

    cam_data = bpy.data.cameras.new("Render_Camera")
    cam_data.lens = 58
    cam_obj = bpy.data.objects.new("Render_Camera", cam_data)
    col_studio.objects.link(cam_obj)
    scene.camera = cam_obj

    def point_camera(loc, target=(0.0, -0.32, 0.06)):
        cam_obj.location = loc
        direction = Vector(target) - Vector(loc)
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # Configure EEVEE for fast high-quality studio previews
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Pack all generated textures cleanly inside .blend
    bpy.ops.file.pack_all()

    # Save the editable Blender 5.3 project
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # Render multi-angle verification shots (to inspect accuracy vs reference sheet!)
    views = {
        "front_3q": ((-2.4, -3.5, 1.25), (0.0, -0.38, 0.05)),
        "front": ((0.0, -4.1, 0.12), (0.0, -0.35, 0.05)),
        "back": ((0.0, 3.8, 0.22), (0.0, 0.10, 0.08)),
        "top": ((0.0, -0.25, 4.1), (0.0, -0.25, 0.0)),
    }
    for vname, (loc, tgt) in views.items():
        point_camera(loc, tgt)
        scene.render.filepath = os.path.join(RENDER_DIR, f"dslr_{vname}.png")
        bpy.ops.render.render(write_still=True)

    # Leave camera in hero Front 3/4 view & save
    point_camera((-2.4, -3.5, 1.25), (0.0, -0.38, 0.05))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)

    # Export ONLY the DSLR_Camera collection objects to optimized GLB (no studio lights/cameras)
    bpy.ops.object.select_all(action="DESELECT")
    for col in (col_root, col_body, col_controls, col_lens):
        for o in col.objects:
            o.select_set(True)

    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=False,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_nla_strips=True,
        export_optimize_animation_size=True,
        export_cameras=False,
        export_lights=False,
    )

    stats = {
        "blend_path": BLEND_PATH,
        "glb_path": GLB_PATH,
        "glb_size_kb": round(os.path.getsize(GLB_PATH) / 1024.0, 1),
        "mesh_objects": sum(1 for o in bpy.data.objects if o.type == "MESH"),
        "actions": [a.name for a in bpy.data.actions],
        "renders": [os.path.join(RENDER_DIR, f"dslr_{v}.png") for v in views],
    }
    print("DSLR_BUILD_COMPLETE", stats)


if __name__ == "__main__":
    build_camera()
