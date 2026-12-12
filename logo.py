"""شعار 011 - NYX: حروف مصمتة نظيفة (بلوك كامل بلا حواف) + حجم صغير"""

# ── الحجم العادي: حروف مصمتة، كل حرف 6 أسطر ──────────────
BIG = {
    "0": ["██████",
          "██  ██",
          "██  ██",
          "██  ██",
          "██  ██",
          "██████"],
    "1": ["  ██",
          "████",
          "  ██",
          "  ██",
          "  ██",
          "████"],
    "&": ["██████",
          "██  ██",
          " ████ ",
          "██  ██",
          "██  ██",
          " █████"],
    " ": ["   ", "   ", "   ", "   ", "   ", "   "],
    "-": ["      ",
          "      ",
          "██████",
          "██████",
          "      ",
          "      "],
    "N": ["██   ██",
          "███  ██",
          "██ █ ██",
          "██  ███",
          "██   ██",
          "██   ██"],
    "Y": ["██   ██",
          "██   ██",
          " █████ ",
          "   ██  ",
          "   ██  ",
          "   ██  "],
    "X": ["██   ██",
          "██   ██",
          " █████ ",
          " █████ ",
          "██   ██",
          "██   ██"],
}

# ── الحجم الصغير: بكسلات تنرسم بنصف بلوك (3 أسطر) ─────────
SMALL = {
    "0": [".###.", "#...#", "#...#", "#...#", ".###."],
    "1": [".#.", "##.", ".#.", ".#.", "###"],
    "&": [".##..", "#..#.", ".##..", "#..#.", ".##.#"],
    " ": ["..", "..", "..", "..", ".."],
    "-": ["....", "....", "###.", "....", "...."],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#"],
    "Y": ["#...#", ".#.#.", "..#..", "..#..", "..#.."],
    "X": ["#...#", ".#.#.", "..#..", ".#.#.", "#...#"],
}


def big(text="011 - NYX", gap=1):
    rows = [""] * 6
    for i, ch in enumerate(text):
        for y in range(6):
            rows[y] += BIG[ch][y] + (" " * gap if i < len(text) - 1 else "")
    return [r.rstrip() for r in rows]


def small(text="011 - NYX", gap=1):
    px = [""] * 6
    for i, ch in enumerate(text):
        for y in range(5):
            px[y] += SMALL[ch][y] + ("." * gap if i < len(text) - 1 else "")
    px[5] = "." * len(px[0])
    rows = []
    for y in range(0, 6, 2):
        line = ""
        for a, b in zip(px[y], px[y + 1]):
            line += {("#", "#"): "█", ("#", "."): "▀", (".", "#"): "▄"}.get((a, b), " ")
        rows.append(line.rstrip())
    return rows


def pixels(scale, text="011 - NYX", gap=1):
    """شعار بكسلات مكبّر: كل بكسل = scale خانة عرض و scale نص-سطر طول، مع ظل
    يرجّع شبكة أنصاف أسطر فيها: F تعبئة، S ظل، . فاضي"""
    base = [""] * 5
    for i, ch in enumerate(text):
        for y in range(5):
            base[y] += SMALL[ch][y] + ("." * gap if i < len(text) - 1 else "")
    big_rows = []
    for row in base:
        line = "".join(c * scale for c in row)
        big_rows += [line] * scale
    off = max(1, scale // 2)
    W, H = len(big_rows[0]) + off, len(big_rows) + off
    grid = [["."] * W for _ in range(H)]
    for y, line in enumerate(big_rows):
        for x, c in enumerate(line):
            if c == "#":
                grid[y + off][x + off] = "S"
    for y, line in enumerate(big_rows):
        for x, c in enumerate(line):
            if c == "#":
                grid[y][x] = "F"
    if H % 2:
        grid.append(["."] * W)
    return ["".join(r) for r in grid]


# الأحجام من الأصغر للأكبر: (اسم، نوع)
# نستخدم ANSI Shadow النظيف فقط (بدون px المبكسلة)
TIERS = [("tiny", "small"), ("ansi", "big")]


if __name__ == "__main__":
    print("\n".join(big()))
    print()
    print("\n".join(small()))
