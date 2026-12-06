#!/usr/bin/env python3
"""News-image 20261205 v3: 1024x1024 newspaper front page, pure stdlib.

Renders with a small TrueType rasteriser (DejaVu, bundled in fonts/) and a
minimal PNG encoder. No network, no PIL, deterministic output.
"""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data as D

W, H = 1024, 1024

# ------------------------------------------------------------------ TTF
class TTF:
    def __init__(self, path):
        self.raw = open(path, "rb").read()
        self.tables = {}
        n = struct.unpack(">H", self.raw[4:6])[0]
        for i in range(n):
            off = 12 + i * 16
            tag = self.raw[off:off + 4].decode("latin1")
            toff, tlen = struct.unpack(">II", self.raw[off + 8:off + 16])
            self.tables[tag] = (toff, tlen)
        head = self.tables["head"][0]
        self.upem = struct.unpack(">H", self.raw[head + 18:head + 20])[0]
        self.index_fmt = struct.unpack(">h", self.raw[head + 50:head + 52])[0]
        hhea = self.tables["hhea"][0]
        self.ascent = struct.unpack(">h", self.raw[hhea + 4:hhea + 6])[0] / self.upem
        self.nhmetrics = struct.unpack(">H", self.raw[hhea + 34:hhea + 36])[0]
        maxp = self.tables["maxp"][0]
        self.nglyphs = struct.unpack(">H", self.raw[maxp + 4:maxp + 6])[0]
        self._cmap = self._parse_cmap()
        self._glyph_cache = {}

    def _parse_cmap(self):
        off = self.tables["cmap"][0]
        nsub = struct.unpack(">H", self.raw[off + 2:off + 4])[0]
        best = None
        for i in range(nsub):
            plat, enc, suboff = struct.unpack(">HHI", self.raw[off + 4 + i * 8:off + 12 + i * 8])
            fmt = struct.unpack(">H", self.raw[off + suboff:off + suboff + 2])[0]
            if plat == 3 and enc == 1 and fmt == 4:
                best = off + suboff
            elif fmt == 4 and best is None:
                best = off + suboff
        if best is None:
            return {}
        seg2 = struct.unpack(">H", self.raw[best + 6:best + 8])[0]
        seg = seg2 // 2
        p = best + 14
        end = struct.unpack(">%dH" % seg, self.raw[p:p + 2 * seg])
        p += 2 * seg + 2
        start = struct.unpack(">%dH" % seg, self.raw[p:p + 2 * seg])
        p += 2 * seg
        delta = struct.unpack(">%dh" % seg, self.raw[p:p + 2 * seg])
        p += 2 * seg
        roff = p
        ranges = struct.unpack(">%dH" % seg, self.raw[p:p + 2 * seg])
        p += 2 * seg
        glyphs = struct.unpack(">%dH" % ((len(self.raw) - p) // 2),
                               self.raw[p:])
        cmap = {}
        for i in range(seg):
            if start[i] == 0xFFFF and end[i] == 0xFFFF:
                continue
            for c in range(start[i], end[i] + 1):
                if ranges[i] == 0:
                    g = (c + delta[i]) % 65536
                else:
                    idx = (ranges[i] // 2 + (c - start[i]) + i - seg)
                    g = glyphs[idx] if 0 <= idx < len(glyphs) else 0
                    if g:
                        g = (g + delta[i]) % 65536
                if g:
                    cmap[c] = g
        return cmap

    def glyph_index(self, ch):
        return self._cmap.get(ord(ch), 0)

    def _glyph_offset(self, gid):
        loff, _ = self.tables["loca"]
        if self.index_fmt == 0:
            a = struct.unpack(">H", self.raw[loff + gid * 2:loff + gid * 2 + 2])[0] * 2
            b = struct.unpack(">H", self.raw[loff + gid * 2 + 2:loff + gid * 2 + 4])[0] * 2
        else:
            a = struct.unpack(">I", self.raw[loff + gid * 4:loff + gid * 4 + 4])[0]
            b = struct.unpack(">I", self.raw[loff + gid * 4 + 4:loff + gid * 4 + 8])[0]
        return a, b

    def advance(self, gid):
        hoff, _ = self.tables["hmtx"]
        g = min(gid, self.nhmetrics - 1)
        return struct.unpack(">H", self.raw[hoff + g * 4:hoff + g * 4 + 2])[0]

    def _simple_outline(self, off, end):
        ncont = struct.unpack(">h", self.raw[off:off + 2])[0]
        if ncont < 0:
            return None
        p = off + 10
        ends = struct.unpack(">%dH" % ncont, self.raw[p:p + 2 * ncont])
        p += 2 * ncont
        ilen = struct.unpack(">H", self.raw[p:p + 2])[0]
        p += 2 + ilen
        npts = ends[-1] + 1 if ncont else 0
        flags = []
        while len(flags) < npts:
            f = self.raw[p]
            p += 1
            flags.append(f)
            if f & 0x08:
                rep = self.raw[p]
                p += 1
                flags.extend([f] * rep)
        xs = []
        x = 0
        for f in flags:
            if f & 0x02:
                d = self.raw[p]
                p += 1
                x += d if (f & 0x10) else -d
            elif not (f & 0x10):
                x += struct.unpack(">h", self.raw[p:p + 2])[0]
                p += 2
            xs.append(x)
        ys = []
        y = 0
        for f in flags:
            if f & 0x04:
                d = self.raw[p]
                p += 1
                y += d if (f & 0x20) else -d
            elif not (f & 0x20):
                y += struct.unpack(">h", self.raw[p:p + 2])[0]
                p += 2
            ys.append(y)
        pts = [(xs[i], ys[i], bool(flags[i] & 0x01)) for i in range(npts)]
        contours = []
        s = 0
        for e in ends:
            contours.append(pts[s:e + 1])
            s = e + 1
        return contours

    def _composite_outline(self, off, depth=0):
        if depth > 4:
            return []
        p = off + 10
        contours = []
        while True:
            flags, comp = struct.unpack(">HH", self.raw[p:p + 4])
            p += 4
            if flags & 0x0001:
                dx, dy = struct.unpack(">hh", self.raw[p:p + 4])
                p += 4
            else:
                dx, dy = self.raw[p], self.raw[p + 1]
                p += 2
                if dx >= 128:
                    dx -= 256
                if dy >= 128:
                    dy -= 256
            a, b, c, d = 1.0, 0.0, 0.0, 1.0
            if flags & 0x0008:
                s = struct.unpack(">h", self.raw[p:p + 2])[0] / 16384.0
                p += 2
                a = d = s
            elif flags & 0x0080:
                a, b = struct.unpack(">hh", self.raw[p:p + 4])
                c, dd = struct.unpack(">hh", self.raw[p + 4:p + 8])
                p += 8
                a, b, c, d = a / 16384.0, b / 16384.0, c / 16384.0, dd / 16384.0
            elif flags & 0x0040:
                a, d = struct.unpack(">hh", self.raw[p:p + 4])
                p += 4
                a, d = a / 16384.0, d / 16384.0
            # args are point indices, not offsets, when not XY values
            if not (flags & 0x0002):
                dx, dy = 0, 0
            sub = self.outline(comp, depth + 1)
            for contour in sub:
                contours.append([ (a * x + c * y + dx, b * x + d * y + dy, on)
                                  for (x, y, on) in contour ])
            if not (flags & 0x0020):
                break
        return contours

    def outline(self, gid, depth=0):
        a, b = self._glyph_offset(gid)
        if b <= a:
            return []
        goff = self.tables["glyf"][0] + a
        ncont = struct.unpack(">h", self.raw[goff:goff + 2])[0]
        if ncont >= 0:
            return self._simple_outline(goff, b) or []
        return self._composite_outline(goff, depth)

    def _flatten(self, contour):
        """Contour -> list of line segments (font units)."""
        pts = contour
        n = len(pts)
        if n == 0:
            return []
        # rotate so we start at an on-curve point (or implied midpoint)
        if pts[0][2]:
            start = pts[0][:2]
            seq = pts
        else:
            start = ((pts[-1][0] + pts[0][0]) / 2.0,
                     (pts[-1][1] + pts[0][1]) / 2.0)
            seq = pts
        segs = []
        cur = start
        i = 0
        # walk: index into seq, starting after the start point
        idx = 0
        if not pts[0][2]:
            idx = 0  # first point is off-curve; handled as control below
        else:
            idx = 1
        count = 0
        while count < n:
            p = seq[idx % n]
            if p[2]:
                segs.append((cur, p[:2]))
                cur = p[:2]
                idx += 1
                count += 1
            else:
                q = seq[(idx + 1) % n]
                if q[2]:
                    end = q[:2]
                    idx += 2
                    count += 2
                else:
                    end = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
                    idx += 1
                    count += 1
                # quadratic bezier cur -> p -> end, subdivide
                steps = 10
                prev = cur
                for s in range(1, steps + 1):
                    t = s / steps
                    x = (1 - t) ** 2 * cur[0] + 2 * (1 - t) * t * p[0] + t * t * end[0]
                    y = (1 - t) ** 2 * cur[1] + 2 * (1 - t) * t * p[1] + t * t * end[1]
                    segs.append((prev, (x, y)))
                    prev = (x, y)
                cur = end
        # close the contour back to the start point (implicit in TrueType)
        if cur != start:
            segs.append((cur, start))
        return segs

    def render_glyph(self, gid, px):
        """Return (bitmap bytes, w, h, xoff, yoff, advance_px)."""
        key = (gid, px)
        if key in self._glyph_cache:
            return self._glyph_cache[key]
        scale = px / self.upem
        adv = self.advance(gid) * scale
        contours = self.outline(gid)
        segs = []
        for c in contours:
            for (x0, y0), (x1, y1) in self._flatten(c):
                segs.append((x0 * scale, -y0 * scale, x1 * scale, -y1 * scale))
        if not segs:
            out = (b"", 0, 0, 0, 0, adv)
            self._glyph_cache[key] = out
            return out
        xs = [s[0] for s in segs] + [s[2] for s in segs]
        ys = [s[1] for s in segs] + [s[3] for s in segs]
        minx, maxx = min(xs), max(xs)
        miny, maxy = min(ys), max(ys)
        SS = 3
        ox = int(math.floor(minx))
        oy = int(math.floor(miny))
        w = int(math.ceil(maxx)) - ox + 1
        h = int(math.ceil(maxy)) - oy + 1
        if w <= 0 or h <= 0 or w > 400 or h > 400:
            out = (b"", 0, 0, 0, 0, adv)
            self._glyph_cache[key] = out
            return out
        sub = bytearray(w * SS * h * SS)
        for ysub in range(h * SS):
            yc = oy + (ysub + 0.5) / SS
            crosses = []
            for (x0, y0, x1, y1) in segs:
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    t = (yc - y0) / (y1 - y0) if y1 != y0 else 0
                    crosses.append((x0 + t * (x1 - x0), 1 if y1 > y0 else -1))
            crosses.sort()
            wind = 0
            j = 0
            while j < len(crosses):
                x0c = crosses[j][0]
                wind += crosses[j][1]
                j += 1
                while j < len(crosses) and wind == 0:
                    break
                # fill from x0c to next crossing while winding != 0
                if wind != 0 and j < len(crosses):
                    x1c = crosses[j][0]
                    xa = max(0, int(math.floor((x0c - ox) * SS)))
                    xb = min(w * SS, int(math.ceil((x1c - ox) * SS)))
                    for xs_ in range(xa, xb):
                        sub[ysub * w * SS + xs_] = 1
        # downsample 3x3 -> alpha 0..255
        bmp = bytearray(w * h)
        for yy in range(h):
            for xx in range(w):
                s = 0
                for dy in range(SS):
                    base = (yy * SS + dy) * w * SS + xx * SS
                    s += sub[base] + sub[base + 1] + sub[base + 2]
                bmp[yy * w + xx] = min(255, s * 255 // (SS * SS))
        out = (bytes(bmp), w, h, ox, oy, adv)
        self._glyph_cache[key] = out
        return out

    def text_width(self, text, px):
        return sum(self.render_glyph(self.glyph_index(ch), px)[5]
                   for ch in text)

# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def blend(self, x, y, c, a):
        if 0 <= x < self.w and 0 <= y < self.h and a > 0:
            i = self._idx(x, y)
            if a >= 255:
                self.px[i], self.px[i + 1], self.px[i + 2] = c
            else:
                self.px[i] = (self.px[i] * (255 - a) + c[0] * a) // 255
                self.px[i + 1] = (self.px[i + 1] * (255 - a) + c[1] * a) // 255
                self.px[i + 2] = (self.px[i + 2] * (255 - a) + c[2] * a) // 255

    def fill_rect(self, x, y, w, h, c):
        x, y, w, h = int(x), int(y), int(w), int(h)
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        cx, cy, r = int(cx), int(cy), int(r)
        if fill:
            for yy in range(cy - r, cy + r + 1):
                dx = int(math.sqrt(max(0, r * r - (yy - cy) ** 2)))
                self.fill_rect(cx - dx, yy, dx * 2 + 1, 1, c)
        else:
            for a in range(360):
                self.set(int(cx + r * math.cos(math.radians(a))),
                         int(cy + r * math.sin(math.radians(a))), c)

    def poly(self, pts, c):
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0) if y1 != y0 else 0
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    def text(self, font, px, txt, x, y, c):
        # y is the TOP of the text line (ascender top); baseline sits below.
        baseline = int(y + font.ascent * px)
        cx = x
        for ch in txt:
            gid = font.glyph_index(ch)
            bmp, w, h, ox, oy, adv = font.render_glyph(gid, px)
            if w and h:
                for yy in range(h):
                    for xx in range(w):
                        a = bmp[yy * w + xx]
                        if a:
                            self.blend(int(cx) + ox + xx, baseline + oy + yy, c, a)
            cx += adv
        return cx

    def text_center(self, font, px, txt, cx, y, c):
        w = font.text_width(txt, px)
        return self.text(font, px, txt, int(cx - w / 2), y, c)

    def wrap(self, font, px, txt, width):
        words = txt.split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if font.text_width(trial, px) <= width or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, font, px, txt, x, y, width, c, lh=None):
        lh = lh or int(px * 1.25)
        for line in self.wrap(font, px, txt, width):
            self.text(font, px, line, x, y, c)
            y += lh
        return y

# ------------------------------------------------------------------ PNG
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", comp))
        f.write(chunk(b"IEND", b""))

# ------------------------------------------------------------------ fonts
BASE = os.path.dirname(os.path.abspath(__file__))
SERIF_B = TTF(os.path.join(BASE, "fonts", "DejaVuSerif-Bold.ttf"))
SERIF = TTF(os.path.join(BASE, "fonts", "DejaVuSerif.ttf"))
SANS = TTF(os.path.join(BASE, "fonts", "DejaVuSans.ttf"))
SANS_B = TTF(os.path.join(BASE, "fonts", "DejaVuSans-Bold.ttf"))


def badge(cv, x, y, txt, fill, size=10, pad=5):
    w = int(SANS_B.text_width(txt, size)) + pad * 2
    h = size + 7
    cv.fill_rect(x, y, w, h, fill)
    cv.text(SANS_B, size, txt, x + pad, y + 5, D.WHITE)
    return w


def num_badge(cv, x, y, num, r=11):
    cv.circle(x, y, r, D.WHITE)
    cv.circle(x, y, r - 2, D.NAVY)
    s = str(num)
    w = SANS_B.text_width(s, 12)
    cv.text(SANS_B, 12, s, int(x - w / 2), y - 4, D.WHITE)


# ------------------------------------------------------------------ scenes
def scene(cv, name, x, y, w, h):
    if name == "blast":
        cv.fill_rect(x, y, w, h, (20, 28, 55))
        cv.fill_rect(x, y + h - 18, w, 18, (12, 16, 32))
        for (bx, by, br) in [(w * 0.3, h * 0.55, 16), (w * 0.55, h * 0.4, 20),
                             (w * 0.72, h * 0.6, 13)]:
            cv.circle(x + int(bx), y + int(by), br, (70, 70, 80))
        cx, cy = x + w // 2, y + h // 2 - 4
        for a in range(0, 360, 30):
            r1 = 8
            r2 = 26 if a % 60 == 0 else 16
            p1 = (cx + int(r1 * math.cos(math.radians(a))),
                  cy + int(r1 * math.sin(math.radians(a))))
            p2 = (cx + int(r2 * math.cos(math.radians(a))),
                  cy + int(r2 * math.sin(math.radians(a))))
            cv.line(p1[0], p1[1], p2[0], p2[1], D.ORANGE, 3)
        cv.circle(cx, cy, 10, D.YELLOW)
    elif name == "vote":
        cv.fill_rect(x, y, w, h, (16, 96, 90))
        cv.fill_rect(x + w // 4, y + h - 52, w // 2, 46, (122, 84, 40))
        cv.fill_rect(x + w // 4 - 4, y + h - 56, w // 2 + 8, 8, (150, 108, 55))
        for i, c in enumerate([(214, 164, 32), (198, 32, 32), (30, 90, 180)]):
            cv.circle(x + w // 2 - 22 + i * 22, y + h - 62, 9, c)
        cv.circle(x + w - 18, y + 16, 12, D.GOLD)
    elif name == "court":
        cv.fill_rect(x, y, w, h, (22, 45, 92))
        cv.poly([(x + 8, y + 14), (x + w - 8, y + 14), (x + w // 2, y + 2)],
                D.WHITE)
        cv.fill_rect(x + 8, y + 14, w - 16, 6, D.WHITE)
        for i in range(3):
            cx = x + w // 4 + i * w // 4
            cv.fill_rect(cx - 5, y + 22, 10, h - 34, D.WHITE)
        cv.fill_rect(x + 8, y + h - 14, w - 16, 6, D.WHITE)
        cv.circle(x + w - 16, y + 14, 8, D.GOLD)
    elif name == "mine":
        cv.fill_rect(x, y, w, h, (196, 164, 110))
        cv.circle(x + w - 20, y + 18, 13, (240, 200, 60))
        cv.fill_rect(x, y + h - 22, w, 22, (150, 118, 70))
        cv.line(x + 14, y + h - 22, x + 40, y + 14, (90, 60, 30), 4)
        cv.line(x + 40, y + 14, x + 66, y + h - 22, (90, 60, 30), 4)
        cv.fill_rect(x + 30, y + 20, 20, 12, (90, 60, 30))
    elif name == "missile":
        cv.fill_rect(x, y, w, h, (24, 60, 110))
        cv.circle(x + 16, y + 16, 10, D.WHITE)
        cv.line(x + w - 14, y + h - 8, x + w // 2, y + 18, D.WHITE, 2)
        cv.line(x + w // 2, y + 18, x + 14, y + h - 30, (200, 200, 200), 2)
        cv.circle(x + w // 2, y + 16, 8, D.ORANGE)
        cv.circle(x + w // 2, y + 16, 4, D.YELLOW)
    elif name == "coin":
        cv.fill_rect(x, y, w, h, (24, 24, 34))
        cv.circle(x + w // 2 - 8, y + h // 2, 22, (224, 122, 32))
        cv.circle(x + w // 2 - 8, y + h // 2, 18, (240, 160, 40))
        cv.text(SANS_B, 22, "B", x + w // 2 - 16, y + h // 2 - 11, D.WHITE)
        cv.line(x + w - 46, y + 12, x + w - 30, y + 26, D.RED, 3)
        cv.line(x + w - 30, y + 26, x + w - 12, y + 40, D.RED, 3)
    elif name == "plane":
        cv.fill_rect(x, y, w, h, (120, 180, 220))
        cv.circle(x + 14, y + 14, 9, D.WHITE)
        cv.poly([(x + 12, y + h // 2 + 4), (x + w - 12, y + h // 2 - 2),
                 (x + w - 22, y + h // 2 + 8), (x + 12, y + h // 2 + 12)],
                D.WHITE)
        cv.poly([(x + w // 2, y + h // 2 - 2), (x + w // 2 + 14, y + 6),
                 (x + w // 2 + 22, y + 6), (x + w // 2 + 8, y + h // 2 + 4)],
                (220, 220, 220))
        cv.fill_rect(x + w - 16, y + h // 2 - 14, 6, 14, D.RED)
    elif name == "forum":
        cv.fill_rect(x, y, w, h, (40, 50, 90))
        cv.circle(x + w - 18, y + 16, 11, (240, 200, 90))
        for i, f in enumerate([0.55, 0.85, 0.68, 0.95, 0.5]):
            hh = int((h - 14) * f)
            cv.fill_rect(x + 8 + i * (w // 6), y + h - 12 - hh, w // 8, hh,
                         (90, 100, 140))
        cv.fill_rect(x, y + h - 12, w, 12, (20, 24, 44))
    elif name == "fire":
        cv.fill_rect(x, y, w, h, (200, 90, 30))
        cv.circle(x + w - 20, y + 16, 12, (250, 220, 90))
        cv.poly([(x + w // 2 - 16, y + h - 10), (x + w // 2, y + 8),
                 (x + w // 2 + 16, y + h - 10)], D.YELLOW)
        cv.poly([(x + w // 2 - 8, y + h - 10), (x + w // 2, y + 22),
                 (x + w // 2 + 8, y + h - 10)], D.RED)
        cv.fill_rect(x, y + h - 10, w, 10, (90, 50, 20))
    elif name == "storm":
        cv.fill_rect(x, y, w, h, (90, 100, 115))
        for (bx, by, br) in [(w * 0.3, 16, 12), (w * 0.55, 12, 15),
                             (w * 0.75, 18, 11)]:
            cv.circle(x + int(bx), y + int(by), br, (50, 55, 70))
        cv.poly([(x + w // 2 + 4, y + 22), (x + w // 2 - 6, y + 38),
                 (x + w // 2 + 2, y + 38), (x + w // 2 - 6, y + 54),
                 (x + w // 2 + 8, y + 32), (x + w // 2, y + 32)],
                D.YELLOW)
        for i in range(4):
            cv.line(x + 10 + i * 12, y + h - 16, x + 6 + i * 12, y + h - 4,
                    (170, 190, 220), 2)
    elif name == "blockade":
        cv.fill_rect(x, y, w, h, (150, 150, 145))
        cv.fill_rect(x, y + h - 18, w, 18, (80, 80, 80))
        for i in range(5):
            cv.fill_rect(x + 6 + i * (w // 5), y + h // 2 - 8, w // 10, 16,
                         D.YELLOW if i % 2 == 0 else (30, 30, 30))
        cv.fill_rect(x + 6, y + h // 2 - 12, w - 12, 4, (60, 60, 60))
    elif name == "rally":
        cv.fill_rect(x, y, w, h, (30, 90, 140))
        for i in range(6):
            hx = x + 12 + i * (w // 6)
            cv.circle(hx, y + h - 16, 8, (220, 180, 140))
            cv.fill_rect(hx - 9, y + h - 10, 18, 10, (200, 60, 60) if i % 2 else (30, 90, 180))
        cv.line(x + w - 14, y + 8, x + w - 14, y + h - 24, (255, 255, 255), 2)
        cv.poly([(x + w - 14, y + 8), (x + w - 2, y + 14), (x + w - 14, y + 20)],
                D.GOLD)
    elif name == "football":
        cv.fill_rect(x, y, w, h, (28, 120, 60))
        cv.line(x, y + h // 2, x + w, y + h // 2, D.WHITE, 2)
        cv.circle(x + w // 2, y + h // 2, 12, D.WHITE, fill=False)
        cv.circle(x + w - 18, y + h - 16, 8, D.WHITE)
        cv.circle(x + w - 18, y + h - 16, 8, (30, 30, 30), fill=False)


# ------------------------------------------------------------------ cards
def hero_card(cv, s, x, y, w, h):
    cv.fill_rect(x, y, w, h, D.CARD)
    cv.rect(x, y, w, h, D.LINE, 1)
    ih = 96
    scene(cv, s["scene"], x + 1, y + 1, w - 2, ih)
    badge(cv, x + 10, y + 10, s["label"], D.RED, 11)
    num_badge(cv, x + w - 18, y + 18, s["num"])
    ty = y + ih + 8
    cv.text(SANS_B, 11, "%s \u00b7 %s" % (s["region"], s["topic"]), x + 10, ty, D.RED)
    ty += 18
    ty = cv.para(SANS_B, 17, s["head"], x + 10, ty, w - 20, D.INK, 21)
    ty += 4
    ty = cv.para(SANS, 12, s["body"], x + 10, ty, w - 20, (40, 40, 40), 14)
    ty += 3
    cv.text(SANS_B, 11, "WHY IT MATTERS", x + 10, ty, D.NAVY2)
    ty += 14
    cv.para(SANS, 11, s["why"], x + 10, ty, w - 20, D.GREY, 13)
    fy = y + h - 20
    cv.line(x + 10, fy - 6, x + w - 10, fy - 6, D.LINE, 1)
    cv.text(SANS, 10, "5 Dec \u00b7 %s" % s["src"], x + 10, fy, D.GREY)
    bw = int(SANS_B.text_width(s["badge"], 9)) + 10
    badge(cv, x + w - 10 - bw, fy - 3, s["badge"], D.BADGE_FILL[s["badge"]], 9)


def small_card(cv, s, x, y, w, h):
    cv.fill_rect(x, y, w, h, D.CARD)
    cv.rect(x, y, w, h, D.LINE, 1)
    ih = 34
    scene(cv, s["scene"], x + 1, y + 1, w - 2, ih)
    badge(cv, x + 6, y + 6, s["label"], D.RED, 8)
    num_badge(cv, x + w - 13, y + 13, s["num"], 9)
    ty = y + ih + 4
    cv.text(SANS_B, 9, "%s \u00b7 %s" % (s["region"], s["topic"]), x + 7, ty, D.RED)
    ty += 12
    ty = cv.para(SANS_B, 12, s["head"], x + 7, ty, w - 14, D.INK, 14)
    ty += 2
    cv.para(SANS, 10, s["body"], x + 7, ty, w - 14, (40, 40, 40), 12)
    fy = y + h - 15
    cv.line(x + 7, fy - 5, x + w - 7, fy - 5, D.LINE, 1)
    cv.text(SANS, 9, "5 Dec \u00b7 %s" % s["src"], x + 7, fy, D.GREY)
    bw = int(SANS_B.text_width(s["badge"], 8)) + 8
    badge(cv, x + w - 7 - bw, fy - 3, s["badge"], D.BADGE_FILL[s["badge"]], 8)


# ------------------------------------------------------------------ map
def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, D.SEA)
    cv.rect(x, y, w, h, D.LINE, 1)
    cv.text(SANS_B, 11, "WHERE IT HAPPENED \u00b7 PINS 1-13 \u00b7 6 CONTINENTS",
            x + 8, y + 7, D.NAVY)
    mx, my, mw, mh = x + 4, y + 24, w - 8, h - 28

    def proj(lon, lat):
        px = mx + (lon + 170.0) / 350.0 * mw
        py = my + (72.0 - lat) / 127.0 * mh
        return int(px), int(py)

    for poly in D.CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in poly], D.LAND)
    # pin true points
    pins = {}
    for s in D.HEROES + D.SMALL:
        pins[s["num"]] = proj(s["lon"], s["lat"])
    for num, (px, py) in pins.items():
        dx, dy = D.PIN_OFFSETS.get(num, (0, 0))
        qx, qy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            cv.line(px, py, qx, qy, D.NAVY, 1)
        cv.circle(qx, qy, 9, D.WHITE)
        cv.circle(qx, qy, 8, D.RED)
        s = str(num)
        tw = SANS_B.text_width(s, 10)
        cv.text(SANS_B, 10, s, int(qx - tw / 2), qy - 5, D.WHITE)


# ------------------------------------------------------------------ build
def build():
    cv = Canvas(W, H, D.PAPER)
    # ---- header band
    cv.fill_rect(0, 0, W, 116, D.NAVY)
    cv.fill_rect(0, 116, W, 3, D.GOLD)
    cv.text(SANS_B, 13, "THE WORLD IN ONE DAY", 28, 16, D.GOLD)
    # title: "Saturday 5 " white + "December" gold + " 2026" white
    tx = 28
    tx = cv.text(SERIF_B, 46, "Saturday 5 ", tx, 34, D.WHITE)
    tx = cv.text(SERIF_B, 46, "December", tx, 34, D.GOLD)
    tx = cv.text(SERIF_B, 46, " 2026", tx, 34, D.WHITE)
    cv.text(SANS, 15,
            "Gambia votes \u00b7 Ukraine blackout \u00b7 first US military execution "
            "since 1961 \u00b7 Reko Diq siege",
            28, 92, (210, 215, 235))
    # top-right story-count box
    bx, by, bw, bh = 806, 14, 190, 88
    cv.rect(bx, by, bw, bh, D.GOLD, 2)
    cv.text_center(SANS_B, 26, "30 STORIES", bx + bw // 2, by + 12, D.WHITE)
    cv.text_center(SANS_B, 12, "ALL FROM 5 DEC 2026", bx + bw // 2, by + 46, D.GOLD)
    cv.text_center(SANS, 11, "6 CONTINENTS", bx + bw // 2, by + 64, (210, 215, 235))
    # ---- timeline strip
    ty = 130
    cv.text(SANS_B, 12, "THE DAY IN UTC", 28, ty, D.NAVY)
    tx = 152
    for t, label in D.TIMELINE:
        cv.text(SANS_B, 11, t, tx, ty, D.RED)
        tx += 42
        tx = cv.text(SANS, 11, label, tx, ty + 1, D.INK)
        tx += 16
    cv.line(14, 156, 1010, 156, D.LINE, 1)
    # ---- numbers strip
    ny = 166
    cv.text(SANS_B, 12, "SATURDAY IN NUMBERS", 28, ny + 6, D.NAVY)
    nx = 216
    for fig, label, num in D.NUMBERS:
        fx = cv.text(SANS_B, 26, fig, nx, ny, D.NAVY)
        cv.text(SANS_B, 11, str(num), fx + 2, ny - 6, D.RED)
        cv.text(SANS_B, 9, label, nx, ny + 30, D.GREY)
        nx += 140
    cv.line(14, 204, 1010, 204, D.LINE, 1)
    # ---- hero cards
    hx = 14
    for s in D.HEROES:
        hero_card(cv, s, hx, 212, 325, 286)
        hx += 335
    # ---- small cards, two rows of five
    for row in range(2):
        for col in range(5):
            s = D.SMALL[row * 5 + col]
            small_card(cv, s, 14 + col * 201, 506 + row * 138, 191, 130)
    # ---- bottom: map + also panel
    draw_map(cv, 14, 782, 336, 184)
    ax, ay, aw, ah = 358, 782, 652, 184
    cv.fill_rect(ax, ay, aw, ah, D.NAVY)
    cv.text(SANS_B, 13, "ALSO ON SATURDAY 5 DECEMBER \u2014 17 MORE",
            ax + 12, ay + 8, D.GOLD)
    col_w = (aw - 24) // 2
    for i, (num, head, src, bdg) in enumerate(D.ALSO):
        col = 0 if i < 9 else 1
        row = i if i < 9 else i - 9
        ix = ax + 12 + col * (col_w + 8)
        iy = ay + 30 + row * 17
        cv.text(SANS_B, 10, "%d" % num, ix, iy, D.GOLD)
        tw = int(SANS_B.text_width("%d" % num, 10)) + 6
        # headline, truncated to fit with source in brackets
        room = col_w - tw - 8
        txt = head
        while SANS.text_width(txt + " [%s]" % src, 10) > room and len(txt) > 12:
            txt = txt[:-1]
        if txt != head:
            txt = txt.rstrip() + "\u2026"
        cv.text(SANS, 10, txt, ix + tw, iy, D.WHITE)
        sw = SANS.text_width(" [%s]" % src, 10)
        cv.text(SANS, 10, " [%s]" % src, ix + tw + int(SANS.text_width(txt, 10)) + 2,
                iy, (160, 170, 200))
    # ---- footer: date check + badge legend
    fy = 976
    cv.text(SANS_B, 10, "DATE CHECK \u2014 LEFT OUT, NOT 5 DEC:",
            14, fy, D.RED)
    lx = 14 + int(SANS_B.text_width("DATE CHECK \u2014 LEFT OUT, NOT 5 DEC:  ", 10))
    items = "  \u00b7  ".join("%s (%s)" % (t, d) for t, d in D.LEFT_OUT)
    cv.text(SANS, 10, items, lx, fy, D.INK)
    ly = fy + 18
    cv.text(SANS_B, 10, "BADGES:", 14, ly, D.NAVY)
    lx = 14 + int(SANS_B.text_width("BADGES:  ", 10))
    parts = [("CONFIRMED", D.GREEN, "2+ outlets"),
             ("OFFICIAL", D.BLUE, "government / institution"),
             ("REPORTED", D.ORANGE, "single source"),
             ("CLAIM", D.PURPLE, "unverified")]
    for name, col, desc in parts:
        cv.circle(lx + 5, ly + 5, 4, col)
        lx += 13
        lx = cv.text(SANS_B, 10, name, lx, ly, D.INK)
        lx += 4
        lx = cv.text(SANS, 10, desc, lx, ly, D.GREY)
        lx += 16
    cv.text(SANS, 9, "Drawn illustrations, not photos \u00b7 All stories 5 Dec 2026",
            14, ly + 16, D.LGREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    write_png(path, cv)
    print("wrote %s (%d bytes)" % (path, os.path.getsize(path)))


if __name__ == "__main__":
    main()
