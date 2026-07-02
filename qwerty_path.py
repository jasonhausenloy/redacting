#!/usr/bin/env python3
"""QWERTY path checker.

A word is VALID iff the polyline joining its key centers (standard ANSI
stagger: home row +0.25u, bottom row +0.75u vs top row) never touches or
crosses itself. Consecutive segments may share only their joint vertex
(doubling straight back = invalid). Doubled letters collapse to one point.
Coordinates are scaled x4 so everything is exact integer arithmetic.
"""
import re
import sys

COORDS = {}
for letters, x0, y in (("qwertyuiop", 0, 0), ("asdfghjkl", 1, 4), ("zxcvbnm", 3, 8)):
    for i, ch in enumerate(letters):
        COORDS[ch] = (x0 + 4 * i, y)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def on_seg(p, q, r):
    return (min(p[0], q[0]) <= r[0] <= max(p[0], q[0])
            and min(p[1], q[1]) <= r[1] <= max(p[1], q[1]))


def segs_touch(p1, p2, p3, p4):
    """Closed-segment intersection: True if segments share ANY point."""
    d1 = cross(p3, p4, p1)
    d2 = cross(p3, p4, p2)
    d3 = cross(p1, p2, p3)
    d4 = cross(p1, p2, p4)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and \
       ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return True
    if d1 == 0 and on_seg(p3, p4, p1):
        return True
    if d2 == 0 and on_seg(p3, p4, p2):
        return True
    if d3 == 0 and on_seg(p1, p2, p3):
        return True
    if d4 == 0 and on_seg(p1, p2, p4):
        return True
    return False


def valid(word):
    w = [c for c in word.lower() if c.isalpha()]
    if not w:
        return True  # no letters -> nothing to draw
    if any(c not in COORDS for c in w):
        return False
    pts = [COORDS[w[0]]]
    for c in w[1:]:
        p = COORDS[c]
        if p != pts[-1]:
            pts.append(p)
    if len(pts) <= 2:
        return True
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    for i in range(len(segs)):
        for j in range(i + 1, len(segs)):
            a, b = segs[i], segs[j]
            if j == i + 1:
                # share joint b[0]; must not double back along same line
                d1 = (b[0][0] - a[0][0], b[0][1] - a[0][1])
                d2 = (b[1][0] - b[0][0], b[1][1] - b[0][1])
                if d1[0] * d2[1] - d1[1] * d2[0] == 0 and \
                   d1[0] * d2[0] + d1[1] * d2[1] < 0:
                    return False
            else:
                if segs_touch(a[0], a[1], b[0], b[1]):
                    return False
    return True


def tokens(text):
    """Words as typed: apostrophes vanish (don't -> dont)."""
    for m in re.finditer(r"[A-Za-z](?:[A-Za-z']*[A-Za-z])?", text):
        yield m.group(0).replace("'", ""), m.start()


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    if mode == "check":
        for w in sys.argv[2:]:
            print(("YES " if valid(w) else "no  ") + w)
    elif mode == "dict":
        path = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/dict/words"
        ok = []
        with open(path) as f:
            for line in f:
                w = line.strip()
                if w and valid(w):
                    ok.append(w.lower())
        ok = sorted(set(ok), key=lambda w: (-len(w), w))
        for w in ok:
            print(w)
    elif mode == "file":
        bad = {}
        text = open(sys.argv[2]).read()
        for w, pos in tokens(text):
            if not valid(w):
                bad.setdefault(w.lower(), []).append(pos)
        if not bad:
            print("ALL WORDS PASS")
        else:
            for w in sorted(bad):
                print(f"BAD: {w}  (x{len(bad[w])})")
            sys.exit(1)
    elif mode == "filter":
        # read words from stdin, print only the valid ones (keeps order)
        for line in sys.stdin:
            w = line.strip()
            if w and valid(w):
                print(w)


if __name__ == "__main__":
    main()
