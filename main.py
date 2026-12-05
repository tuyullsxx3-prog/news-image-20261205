"""news-image-20261205 v2 — Saturday 5 December 2026, the world in one image.

Pure Python 3 stdlib. Renders a 4000x5000 PNG with a small TrueType
rasteriser (DejaVu fonts bundled in this repo), a scanline polygon filler
and a zlib PNG encoder. No network, no third-party packages, deterministic.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import (MAIN, GRID, ALSO, LEFT_OUT, NUMBERS, CONTINENTS,
                  PIN_OFFSETS, NAVY, NAVY2, NAVY3, WHITE, INK, GREY,
                  LGREY, PAPER, CARD, LINE, GOLD, RED, GREEN, TEAL,
                  SKY, SEA, LAND, LAND2, ORANGE, YELLOW)

W, H = 4000, 5000
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "output")
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ TTF font
def _u16(b, o):
    return struct.unpack_from(">H", b, o)[0]

def _i16(b, o):
    return struct.unpack_from(">h", b, o)[0]

def _u32(b, o):
    return struct.unpack_from(">I", b, o)[0]

class Font:
    """Minimal TrueType reader: cmap fmt4/12, glyf (simple + composite)."""

    def __init__(self, path):
        self.data = open(path, "rb").read()
        d = self.data
        n = _u16(d, 4)
        tables = {}
        for i in range(n):
            o = 12 + 16 * i
            tag = d[o:o + 4].decode("latin1")
            tables[tag] = (_u32(d, o + 8), _u32(d, o + 12))
        self.tables = tables
        head = tables["head"][0]
        self.units_per_em = _u16(d, head + 18)
        self.index_to_loc_format = _i16(d, head + 50)
        maxp = tables["maxp"][0]
        self.num_glyphs = _u16(d, maxp + 4)
        hhea = tables["hhea"][0]
        self.num_hmetrics = _u16(d, hhea + 34)
        self.ascent = _i16(d, hhea + 4)
        self.descent = _i16(d, hhea + 6)
        self._cmap = self._parse_cmap()
        hmtx = tables["hmtx"][0]
        self.advances = []
        for i in range(self.num_hmetrics):
            self.advances.append(_u16(d, hmtx + 4 * i))
        if self.num_glyphs > self.num_hmetrics:
            last = self.advances[-1]
            self.advances += [last] * (self.num_glyphs - self.num_hmetrics)
        self._glyph_cache = {}

    def _parse_cmap(self):
        d = self.data
        base, _ = self.tables["cmap"]
        n = _u16(d, base + 2)
        best = None
        for i in range(n):
            pid = _u16(d, base + 4 + 8 * i)
            eid = _u16(d, base + 6 + 8 * i)
            off = _u32(d, base + 8 + 8 * i)
            fmt = _u16(d, base + off)
            if fmt == 12 and pid == 3:
                return self._cmap12(base + off)
            if fmt == 4 and pid == 3 and best is None:
                best = base + off
        return self._cmap4(best)

    def _cmap12(self, o):
        d = self.data
        n = _u32(d, o + 12)
        m = {}
        for i in range(n):
            s = _u32(d, o + 16 + 12 * i)
            e = _u32(d, o + 20 + 12 * i)
            g = _u32(d, o + 24 + 12 * i)
            for c in range(s, e + 1):
                m[c] = g + (c - s)
        return m

    def _cmap4(self, o):
        d = self.data
        seg = _u16(d, o + 6) // 2
        end = [ _u16(d, o + 14 + 2 * i) for i in range(seg)]
        start = [_u16(d, o + 16 + 2 * seg + 2 * i) for i in range(seg)]
        delta = [_i16(d, o + 16 + 4 * seg + 2 * i) for i in range(seg)]
        roff = [ _u16(d, o + 16 + 6 * seg + 2 * i) for i in range(seg)]
        m = {}
        for i in range(seg):
            if end[i] == 0xFFFF and start[i] == 0xFFFF:
                continue
            for c in range(start[i], end[i] + 1):
                if roff[i]:
                    go = o + 16 + 6 * seg + 2 * i + roff[i] + 2 * (c - start[i])
                    m[c] = _u16(d, go)
                else:
                    m[c] = (c + delta[i]) % 65536
        return m

    def glyph_id(self, ch):
        return self._cmap.get(ord(ch), 0)

    def _glyph_outline(self, gid):
        """Return list of contours; each contour is a list of (x, y, on_curve)."""
        if gid in self._glyph_cache:
            return self._glyph_cache[gid]
        d = self.data
        loca, _ = self.tables["loca"]
        glyf, _ = self.tables["glyf"]
        if self.index_to_loc_format == 1:
            g0 = _u32(d, loca + 4 * gid)
            g1 = _u32(d, loca + 4 * (gid + 1))
        else:
            g0 = 2 * _u16(d, loca + 2 * gid)
            g1 = 2 * _u16(d, loca + 2 * (gid + 1))
        if g1 <= g0:
            self._glyph_cache[gid] = []
            return []
        o = glyf + g0
        ncont = _i16(d, o)
        contours = []
        if ncont >= 0:
            ends = [_u16(d, o + 10 + 2 * i) for i in range(ncont)]
            npts = ends[-1] + 1 if ends else 0
            ilen = _u16(d, o + 10 + 2 * ncont)
            ipos = o + 10 + 2 * ncont + 2 + ilen  # skip instructionLength + instructions
            flags = []
            i = 0
            while len(flags) < npts:
                f = d[ipos]
                ipos += 1
                flags.append(f)
                if f & 8:
                    rep = d[ipos]
                    ipos += 1
                    flags.extend([f] * rep)
            xs = []
            x = 0
            for f in flags:
                if f & 2:
                    dx = d[ipos]
                    ipos += 1
                    x += dx if (f & 16) else -dx
                elif not (f & 16):
                    x += _i16(d, ipos)
                    ipos += 2
                xs.append(x)
            ys = []
            y = 0
            for f in flags:
                if f & 4:
                    dy = d[ipos]
                    ipos += 1
                    y += dy if (f & 32) else -dy
                elif not (f & 32):
                    y += _i16(d, ipos)
                    ipos += 2
                ys.append(y)
            idx = 0
            for e in ends:
                pts = [(xs[j], ys[j], bool(flags[j] & 1))
                       for j in range(idx, e + 1)]
                idx = e + 1
                contours.append(pts)
        else:
            # composite glyph: recurse into components
            p = o + 10
            while True:
                fl = _u16(d, p)
                cg = _u16(d, p + 2)
                p += 4
                dx = dy = 0
                if fl & 1:
                    dx = _i16(d, p)
                    dy = _i16(d, p + 2)
                    p += 4
                elif fl & 2:
                    dx = d[p]
                    dy = d[p + 1]
                    if not (fl & 4):
                        dx = -dx
                    if not (fl & 8):
                        dy = -dy
                    p += 2
                sx = sy = 1.0
                if fl & 8:
                    sx = _i16(d, p) / 16384.0
                    sy = sx
                    p += 2
                elif fl & 64:
                    sx = _i16(d, p) / 16384.0
                    sy = _i16(d, p + 2) / 16384.0
                    p += 4
                elif fl & 128:
                    p += 8  # 2x2 matrix, ignore shear (rare in DejaVu)
                sub = self._glyph_outline(cg)
                for pts in sub:
                    contours.append([(x * sx + dx, y * sy + dy, on)
                                     for (x, y, on) in pts])
                if not (fl & 32):
                    break
        self._glyph_cache[gid] = contours
        return contours


def _flatten(pts, scale):
    """Expand a contour to a polyline of (x, y) points in pixel space,
    handling off-curve points as quadratic Bezier control points."""
    if not pts:
        return []
    n = len(pts)
    start = 0
    for i, p in enumerate(pts):
        if p[2]:
            start = i
            break
    else:
        pts = [((pts[i][0] + pts[(i + 1) % n][0]) / 2,
                (pts[i][1] + pts[(i + 1) % n][1]) / 2, True)
               for i in range(n)]
        start = 0
    ordered = pts[start:] + pts[:start]
    out = [(ordered[0][0] * scale, -ordered[0][1] * scale)]
    i = 1
    while i < len(ordered):
        p = ordered[i]
        if p[2]:
            out.append((p[0] * scale, -p[1] * scale))
            i += 1
        else:
            if i + 1 < len(ordered):
                nxt = ordered[i + 1]
                if nxt[2]:
                    end = (nxt[0], nxt[1])
                    i += 2
                else:
                    end = ((p[0] + nxt[0]) / 2, (p[1] + nxt[1]) / 2)
                    i += 1
            else:
                end = (ordered[0][0], ordered[0][1])
                i += 1
            x0, y0 = out[-1]
            cx, cy = p[0] * scale, -p[1] * scale
            x1, y1 = end[0] * scale, -end[1] * scale
            dist = max(abs(cx - x0), abs(cy - y0), abs(x1 - cx), abs(y1 - cy))
            steps = max(2, int(dist / 10) + 1)
            for s in range(1, steps + 1):
                t = s / steps
                mt = 1 - t
                out.append((mt * mt * x0 + 2 * mt * t * cx + t * t * x1,
                            mt * mt * y0 + 2 * mt * t * cy + t * t * y1))
    return out


def raster_runs(font, ch, px):
    """Rasterise one glyph at pixel size px -> list of (dy, x0, x1) runs,
    plus advance width in pixels. dy is measured down from the baseline."""
    scale = px / font.units_per_em
    gid = font.glyph_id(ch)
    contours = font._glyph_outline(gid)
    adv = font.advances[gid] * scale
    if not contours:
        return [], adv
    edges = []
    ymin = 10 ** 9
    ymax = -10 ** 9
    for pts in contours:
        poly = _flatten(pts, scale)
        if len(poly) < 2:
            continue
        for i in range(len(poly)):
            x0, y0 = poly[i]
            x1, y1 = poly[(i + 1) % len(poly)]
            if y0 == y1:
                continue
            if y0 > y1:
                x0, x1, y0, y1 = x1, x0, y1, y0
            edges.append([y0, y1, x0, (x1 - x0) / (y1 - y0)])
            ymin = min(ymin, y0)
            ymax = max(ymax, y1)
    if not edges:
        return [], adv
    edges.sort(key=lambda e: e[0])
    runs = []
    active = []
    ei = 0
    y_lo = int(ymin)
    y_hi = int(ymax) + 1
    for y in range(y_lo, y_hi):
        yc = y + 0.5
        while ei < len(edges) and edges[ei][0] <= yc:
            active.append(edges[ei])
            ei += 1
        active = [e for e in active if e[1] > yc]
        xs = sorted(e[2] + (yc - e[0]) * e[3] for e in active)
        for i in range(0, len(xs) - 1, 2):
            x0 = int(xs[i] + 0.5)
            x1 = int(xs[i + 1] + 0.5)
            if x1 > x0:
                runs.append((y, x0, x1))
    return runs, adv


FONTS = {}
RUN_CACHE = {}

def get_font(bold):
    if bold not in FONTS:
        here = os.path.dirname(os.path.abspath(__file__))
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        FONTS[bold] = Font(os.path.join(here, name))
    return FONTS[bold]

def glyph_runs(ch, px, bold):
    key = (ch, px, bold)
    r = RUN_CACHE.get(key)
    if r is None:
        r = raster_runs(get_font(bold), ch, px)
        RUN_CACHE[key] = r
    return r

def text_width(s, px, bold=False):
    w = 0.0
    for ch in s:
        _, adv = glyph_runs(ch, px, bold)
        w += adv
    return w

def wrap_text(s, px, bold, max_w):
    words = s.split(" ")
    lines = []
    cur = ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if text_width(trial, px, bold) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def _clip(self, x0, y0, x1, y1):
        x0 = max(0, int(x0))
        y0 = max(0, int(y0))
        x1 = min(self.w, int(x1))
        y1 = min(self.h, int(y1))
        return x0, y0, x1, y1

    def rect(self, x, y, w, h, col):
        x0, y0, x1, y1 = self._clip(x, y, x + w, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(col) * (x1 - x0)
        stride = self.w * 3
        for yy in range(y0, y1):
            o = yy * stride + x0 * 3
            self.px[o:o + len(row)] = row

    def hline(self, x, y, w, col, thick=1):
        self.rect(x, y, w, thick, col)

    def vline(self, x, y, h, col, thick=1):
        self.rect(x, y, thick, h, col)

    def disc(self, cx, cy, r, col):
        x0, y0, x1, y1 = self._clip(cx - r, cy - r, cx + r + 1, cy + r + 1)
        for yy in range(y0, y1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy > 0 else 0
            self.rect(cx - dx, yy, 2 * dx + 1, 1, col)

    def ring(self, cx, cy, r, col, thick=4):
        self.disc(cx, cy, r, col)
        self.disc(cx, cy, r - thick, PAPER)

    def line(self, x0, y0, x1, y1, col, thick=3):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            t = i / steps
            self.disc(int(x0 + dx * t), int(y0 + dy * t), thick // 2 + 1, col)

    def poly(self, pts, col):
        """Scanline fill of a polygon (even-odd), pts in canvas coords."""
        if len(pts) < 3:
            return
        edges = []
        ymin = 10 ** 9
        ymax = -10 ** 9
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if y0 == y1:
                continue
            if y0 > y1:
                x0, x1, y0, y1 = x1, x0, y1, y0
            edges.append((y0, y1, x0, (x1 - x0) / (y1 - y0)))
            ymin = min(ymin, y0)
            ymax = max(ymax, y1)
        for y in range(max(0, int(ymin)), min(self.h, int(ymax) + 1)):
            yc = y + 0.5
            xs = sorted(x0 + (yc - y0) * d for (y0, y1, x0, d) in edges
                        if y0 <= yc < y1)
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, col)

    def ellipse(self, cx, cy, rx, ry, col):
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry if ry else 0
            if abs(t) >= 1:
                continue
            dx = int(rx * (1 - t * t) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, col)

    def text(self, s, x, y, px, col, bold=False):
        """Draw text with baseline at y (y = baseline row). Returns width."""
        cx = x
        for ch in s:
            runs, adv = glyph_runs(ch, px, bold)
            for (dy, rx0, rx1) in runs:
                yy = int(y) + dy
                if 0 <= yy < self.h:
                    self.rect(int(cx) + rx0, yy, rx1 - rx0, 1, col)
            cx += adv
        return cx - x

    def text_lines(self, lines, x, y, px, col, bold=False, leading=None):
        if leading is None:
            leading = int(px * 1.22)
        yy = y
        for ln in lines:
            self.text(ln, x, yy, px, col, bold)
            yy += leading
        return yy

    def wrap(self, s, x, y, px, col, max_w, bold=False, leading=None):
        return self.text_lines(wrap_text(s, px, bold, max_w), x, y, px, col,
                               bold, leading)


def png_bytes(cv):
    w, h = cv.w, cv.h
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ------------------------------------------------------------------ illustrations
def ill_gambia(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w - 180, y + 110, 62, (250, 214, 110))
    # green field
    cv.rect(x, y + h - 130, w, 130, (46, 130, 62))
    # ballot drum (Gambia's marble voting), centre-left
    dx, dy, dw, dh = x + 130, y + 120, 380, 300
    cv.rect(dx, dy + 40, dw, dh - 40, (24, 90, 52))
    cv.rect(dx, dy + 40, dw, 60, (198, 32, 32))
    cv.rect(dx, dy + 130, dw, 60, (24, 90, 52))
    cv.rect(dx, dy + 220, dw, 60, (198, 32, 32))
    cv.ellipse(dx + dw // 2, dy + 40, dw // 2, 34, (30, 110, 64))
    cv.ellipse(dx + dw // 2, dy + 40, dw // 2 - 26, 22, (12, 40, 28))
    # marbles dropping in
    for i, mx in enumerate((dx + 90, dx + 200, dx + 300)):
        cv.disc(mx, dy - 30 - i * 34, 22, WHITE)
        cv.disc(mx, dy - 30 - i * 34, 12, (200, 200, 200))
    # polling table + ballot box, right
    tx = x + w - 480
    cv.rect(tx, y + 260, 380, 34, (120, 82, 40))
    cv.rect(tx + 30, y + 294, 26, 126, (96, 64, 32))
    cv.rect(tx + 324, y + 294, 26, 126, (96, 64, 32))
    cv.rect(tx + 90, y + 150, 200, 112, (150, 104, 52))
    cv.rect(tx + 150, y + 138, 80, 14, (12, 12, 12))
    # small Gambian flag on a pole
    cv.rect(tx + 330, y + 40, 10, 120, INK)
    cv.rect(tx + 340, y + 40, 130, 26, (198, 32, 32))
    cv.rect(tx + 340, y + 66, 130, 26, (24, 90, 52))
    cv.rect(tx + 340, y + 92, 130, 26, (24, 60, 140))


def ill_ukraine(cv, x, y, w, h):
    cv.rect(x, y, w, h, (10, 16, 44))
    cv.disc(x + w - 200, y + 110, 58, (238, 228, 190))
    # skyline, lit windows
    bx = x + 40
    for bw, bh in ((210, 260), (170, 330), (240, 210), (190, 360), (220, 250), (180, 300)):
        cv.rect(bx, y + h - 40 - bh, bw, bh, (24, 30, 62))
        for wy in range(y + h - 20 - bh, y + h - 60, 52):
            for wx in range(bx + 22, bx + bw - 22, 52):
                if (wx // 52 + wy // 52) % 3:
                    cv.rect(wx, wy, 20, 26, (250, 200, 60))
        bx += bw + 18
    # a few stars
    for sx, sy in ((x + 90, y + 60), (x + 300, y + 140), (x + w - 420, y + 70),
                   (x + w - 120, y + 200), (x + 520, y + 50)):
        cv.disc(sx, sy, 7, (230, 230, 230))
    # lightning bolt, sized to the skyline
    cx = x + w // 2
    cv.poly([(cx + 20, y + 90), (cx - 60, y + 240), (cx - 5, y + 240),
             (cx - 35, y + 380), (cx + 65, y + 210), (cx + 15, y + 210),
             (cx + 70, y + 90)], (250, 200, 60))


def ill_forthood(cv, x, y, w, h):
    cv.rect(x, y, w, h, (176, 214, 240))
    # US flag, left
    fx, fy, fw, fh = x + 60, y + 60, 430, 230
    for i in range(7):
        cv.rect(fx, fy + i * (fh // 7), fw, fh // 7 + 1,
                (178, 34, 52) if i % 2 == 0 else WHITE)
    cv.rect(fx, fy, 180, 125, (28, 48, 110))
    for r in range(3):
        for c in range(4):
            cv.disc(fx + 26 + c * 44, fy + 24 + r * 40, 9, WHITE)
    # courthouse, right
    cx = x + 620
    cv.rect(cx, y + h - 60, 560, 60, (210, 208, 200))
    cv.rect(cx + 30, y + h - 110, 500, 50, (225, 223, 215))
    for i in range(4):
        cv.rect(cx + 60 + i * 125, y + 230, 52, 220, WHITE)
    cv.poly([(cx - 10, y + 230), (cx + 280, y + 110), (cx + 570, y + 230)],
            (238, 236, 228))
    cv.disc(cx + 280, y + 175, 26, GOLD)
    # scales of justice, far right
    sx = x + w - 190
    cv.rect(sx, y + 300, 10, 150, (120, 90, 20))
    cv.rect(sx - 130, y + 300, 270, 10, (120, 90, 20))
    cv.poly([(sx - 130, y + 310), (sx - 80, y + 310), (sx - 105, y + 400)], GOLD)
    cv.poly([(sx + 130, y + 310), (sx + 80, y + 310), (sx + 105, y + 400)], GOLD)
    cv.rect(sx - 150, y + 400, 110, 12, GOLD)
    cv.rect(sx + 40, y + 400, 110, 12, GOLD)
    cv.rect(sx - 30, y + 450, 70, 14, (120, 90, 20))


ILLUSTRATIONS = {1: ill_gambia, 2: ill_ukraine, 3: ill_forthood}


def badge(cv, x, y, label, col):
    w = int(text_width(label, 44, True)) + 44
    bx = x - w - 16
    cv.rect(bx, y, w, 62, col)
    cv.text(label, bx + 22, y + 46, 44, WHITE, True)
    return w


# ------------------------------------------------------------------ layout
def draw_header(cv):
    cv.rect(0, 0, W, 330, NAVY)
    cv.text("SATURDAY 5 DECEMBER 2026", 60, 185, 148, WHITE, True)
    cv.text("THE WORLD IN ONE DAY  -  42 STORIES  -  6 CONTINENTS", 62, 272, 60, (200, 210, 230))
    cv.text("ONE DAY.", 3400, 150, 82, GOLD, True)
    cv.text("ONE IMAGE.", 3400, 255, 82, WHITE, True)
    cv.rect(0, 330, W, 10, GOLD)


def draw_numbers(cv):
    y0, y1 = 340, 545
    cv.rect(0, y0, W, y1 - y0, PAPER)
    colw = W / 8
    for i, (num, lab) in enumerate(NUMBERS):
        x = int(i * colw) + 34
        if i:
            cv.vline(int(i * colw), y0 + 22, y1 - y0 - 44, LINE, 3)
        cv.text(num, x, 470, 96, NAVY, True)
        cv.wrap(lab, x, 520, 38, GREY, int(colw) - 60, leading=44)


def main_card(cv, st, x, y, w):
    ill_h = 500
    ILLUSTRATIONS[st["num"]](cv, x, y, w, ill_h)
    bw = badge(cv, x + w, y + 24, "CONFIRMED" if st["num"] != 3 else "OFFICIAL",
               GREEN if st["num"] != 3 else NAVY2)
    ty = y + ill_h + 30
    cv.text(str(st["num"]), x, ty + 40, 64, RED, True)
    cv.text(st["region"], x + 78, ty + 40, 52, NAVY, True)
    cv.text(" -  " + st["topic"], x + 78 + int(text_width(st["region"], 52, True)) + 10,
            ty + 40, 52, GREY, True)
    hy = ty + 130
    hy = cv.text_lines(wrap_text(st["head"], 82, True, w)[:3], x, hy, 82, NAVY, True, leading=92)
    by = hy + 18
    by = cv.text_lines(wrap_text(st["body"], 52, False, w)[:3], x, by, 52, INK, leading=62)
    wy = by + 22
    cv.text("WHY IT MATTERS:", x, wy + 40, 48, RED, True)
    wy = cv.text_lines(wrap_text(st["why"], 48, False, w)[:2], x, wy + 88, 48, INK, leading=58)
    cv.text("Source: " + st["src"] + "  -  5 Dec", x, wy + 36, 40, GREY)


def grid_card(cv, st, x, y, w, h):
    cv.rect(x, y, w, h, CARD)
    cv.rect(x, y, w, h, LINE)  # placeholder border overwritten below
    cv.rect(x + 3, y + 3, w - 6, h - 6, CARD)
    cv.text(str(st["num"]), x + 26, y + 62, 58, RED, True)
    rx = x + 26 + int(text_width(str(st["num"]), 58, True)) + 22
    cv.text(st["region"], rx, y + 58, 44, NAVY, True)
    cv.text(" - " + st["topic"], rx + int(text_width(st["region"], 44, True)) + 8,
            y + 58, 44, GREY, True)
    hy = cv.text_lines(wrap_text(st["head"], 56, True, w - 52)[:2], x + 26, y + 118, 56, NAVY, True, leading=62)
    by = cv.text_lines(wrap_text(st["body"], 42, False, w - 52)[:2], x + 26, hy + 10, 42, INK, leading=50)
    cv.text("Source: " + st["src"] + "  -  5 Dec", x + 26, y + h - 16, 36, GREY)


# display offsets (px, in map space) to keep overlapping pins distinct
MAP_OFFSETS = {
    1: (90, 0),     # Banjul: disc east onto West African land, dot on the coast
    3: (0, -80),    # Fort Hood, Texas: disc north into the US interior
    5: (0, 90),     # Riyadh: down, away from Doha
    6: (-80, 0),    # New York: disc west onto US land, dot on the east coast
    8: (0, -130),   # Doha: up
    14: (90, -70),  # central Europe: up-right, away from London
    15: (-100, 0),  # London: left
    10: (0, -60),   # KwaZulu-Natal: up onto the coast
}

def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, SEA)
    def px(lon):
        return x + (lon + 180) / 360.0 * w
    def py(lat):
        return y + (75 - lat) / 135.0 * h
    for poly in CONTINENTS:
        cv.poly([(px(lon), py(lat)) for lon, lat in poly], LAND)
    stories = {s["num"]: s for s in MAIN + GRID}
    for num in range(1, 16):
        st = stories[num]
        tx, ty = px(st["lon"]), py(st["lat"])
        dx, dy = MAP_OFFSETS.get(num, (0, 0))
        ox, oy = tx + dx, ty + dy
        if dx or dy:
            cv.line(int(tx), int(ty), int(ox), int(oy), RED, 5)
            cv.disc(int(tx), int(ty), 10, RED)
        cv.disc(int(ox), int(oy), 42, RED)
        label = str(num)
        tw = text_width(label, 46, True)
        cv.text(label, int(ox - tw / 2), int(oy + 17), 46, WHITE, True)


def draw_also(cv, x, y, w):
    cv.text("ALSO ON SATURDAY  -  STORIES 16-42", x, y + 64, 72, NAVY, True)
    cv.text("Every item below happened on 5 Dec 2026", x + w - 1250, y + 56, 40, GREY)
    colw = (w - 80) // 2
    for col in range(2):
        items = ALSO[col * 14:(col + 1) * 14]
        yy = y + 116
        for num, head, src in items:
            cv.text(str(num), x + col * (colw + 80), yy + 32, 40, RED, True)
            line = head + "  -  " + src + ", 5 Dec"
            cv.text(line, x + col * (colw + 80) + 70, yy + 32, 38, INK)
            yy += 40
    return y + 116 + 14 * 40


def draw_footer(cv):
    y0 = 4540
    cv.rect(0, y0, W, H - y0, NAVY)
    cv.text("EDITOR'S NOTE:  One day, one image. Every story above happened on Saturday 5 December 2026.",
            60, y0 + 44, 42, WHITE)
    cv.text("Figures are the day's reporting as given. Stories are listed with the source that reported them on 5 Dec.",
            60, y0 + 92, 42, (200, 210, 230))
    cv.text("LEFT OUT, NOT 5 DEC:", 60, y0 + 156, 44, GOLD, True)
    yy = y0 + 196
    for i, s in enumerate(LEFT_OUT[:5]):
        cv.text("-  " + s, 60, yy + 32, 38, (200, 210, 230))
        yy += 36
    yy = y0 + 196
    for i, s in enumerate(LEFT_OUT[5:]):
        cv.text("-  " + s, 2050, yy + 32, 38, (200, 210, 230))
        yy += 36
    cv.text("DATE CHECK:  Saturday 5 December 2026", 60, H - 40, 40, WHITE, True)
    cv.text("LEGEND:  OFFICIAL = authority stated it    CONFIRMED = two sources    REPORTED = one source, unconfirmed",
            1150, H - 40, 40, (200, 210, 230))


def main():
    cv = Canvas(W, H, PAPER)
    draw_header(cv)
    draw_numbers(cv)
    # main cards
    y = 575
    cw = (W - 120 - 60) // 3
    for i, st in enumerate(MAIN):
        main_card(cv, st, 60 + i * (cw + 30), y, cw)
    # grid 4x3
    gy = 1990
    gw = (W - 120 - 60) // 4
    gh = 372
    for i, st in enumerate(GRID):
        gx = 60 + (i % 4) * (gw + 20)
        gyy = gy + (i // 4) * (gh + 16)
        grid_card(cv, st, gx, gyy, gw, gh)
    # map
    my = 3160
    cv.text("WHERE IT HAPPENED", 60, my + 62, 72, NAVY, True)
    cv.text("Pins 1-15 match the numbered stories above", 2620, my + 54, 40, GREY)
    draw_map(cv, 60, my + 90, W - 120, 560)
    # also list
    ay = draw_also(cv, 60, my + 680, W - 120)
    draw_footer(cv)
    out = os.path.join(OUT, "entry.png")
    with open(out, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", out)


if __name__ == "__main__":
    main()
