"""Erzeugt assets/alumni.ico und assets/alumni-64.png ohne Zusatzpakete (reines Python)."""
import struct
import zlib
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
BG = (0x21, 0x5C, 0xAF)
FG = (0xFF, 0xFF, 0xFF)


def seg_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    cx, cy = ax + t * dx, ay + t * dy
    return ((px - cx) ** 2 + (py - cy) ** 2) ** 0.5


def render(n: int) -> bytes:
    ss = 4  # Supersampling
    rows = []
    rad = 0.22
    w = 0.085
    pts = [(0.27, 0.53), (0.44, 0.69), (0.74, 0.35)]
    for y in range(n):
        row = bytearray([0])
        for x in range(n):
            a_bg = a_fg = 0
            for sy in range(ss):
                for sx in range(ss):
                    u = (x + (sx + 0.5) / ss) / n
                    v = (y + (sy + 0.5) / ss) / n
                    # abgerundetes Quadrat
                    qx = max(abs(u - 0.5) - (0.5 - rad), 0)
                    qy = max(abs(v - 0.5) - (0.5 - rad), 0)
                    if (qx * qx + qy * qy) ** 0.5 <= rad:
                        a_bg += 1
                        d = min(seg_dist(u, v, *pts[0], *pts[1]), seg_dist(u, v, *pts[1], *pts[2]))
                        if d <= w:
                            a_fg += 1
            tot = ss * ss
            if a_bg == 0:
                row += bytes(4)
                continue
            f = a_fg / a_bg
            col = [round(BG[i] * (1 - f) + FG[i] * f) for i in range(3)]
            row += bytes(col + [round(255 * a_bg / tot)])
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    ASSETS.mkdir(exist_ok=True)
    sizes = [16, 32, 48, 64, 128, 256]
    pngs = {s: render(s) for s in sizes}
    (ASSETS / "alumni-64.png").write_bytes(pngs[64])
    head = struct.pack("<HHH", 0, 1, len(sizes))
    offset = 6 + 16 * len(sizes)
    entries = b""
    data = b""
    for s in sizes:
        p = pngs[s]
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(p), offset + len(data))
        data += p
    (ASSETS / "alumni.ico").write_bytes(head + entries + data)
    print("Icon erstellt:", ASSETS / "alumni.ico")


if __name__ == "__main__":
    main()
