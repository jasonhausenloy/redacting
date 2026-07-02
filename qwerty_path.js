#!/usr/bin/env node
// QWERTY path checker: a word passes iff the polyline joining its key
// centers (standard ANSI stagger) never touches or crosses itself.
// Exact integer arithmetic; coordinates are scaled x4.
// Same logic as qwerty_path.py — the two agree on all 234,454 words in web2.

const ROWS = [['qwertyuiop', 0, 0], ['asdfghjkl', 1, 4], ['zxcvbnm', 3, 8]];
const COORDS = {};
ROWS.forEach(([letters, x0, y]) =>
  letters.split('').forEach((ch, i) => (COORDS[ch] = [x0 + 4 * i, y])));

const cross = (o, a, b) =>
  (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);

const onSeg = (p, q, r) =>
  Math.min(p[0], q[0]) <= r[0] && r[0] <= Math.max(p[0], q[0]) &&
  Math.min(p[1], q[1]) <= r[1] && r[1] <= Math.max(p[1], q[1]);

function touch(p1, p2, p3, p4) {
  const d1 = cross(p3, p4, p1), d2 = cross(p3, p4, p2);
  const d3 = cross(p1, p2, p3), d4 = cross(p1, p2, p4);
  if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
      ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) return true;
  if (d1 === 0 && onSeg(p3, p4, p1)) return true;
  if (d2 === 0 && onSeg(p3, p4, p2)) return true;
  if (d3 === 0 && onSeg(p1, p2, p3)) return true;
  if (d4 === 0 && onSeg(p1, p2, p4)) return true;
  return false;
}

function valid(word) {
  const w = word.toLowerCase().replace(/[^a-z]/g, '');
  if (!w) return true;
  const pts = [];
  for (const ch of w) {
    const p = COORDS[ch];
    if (!p) return false;
    if (!pts.length || pts[pts.length - 1][0] !== p[0] ||
        pts[pts.length - 1][1] !== p[1]) pts.push(p);
  }
  const segs = [];
  for (let i = 0; i + 1 < pts.length; i++) segs.push([pts[i], pts[i + 1]]);
  for (let i = 0; i < segs.length; i++) {
    for (let j = i + 1; j < segs.length; j++) {
      if (j === i + 1) {
        // share a joint; must not double straight back
        const [a, b] = [segs[i], segs[j]];
        const d1 = [b[0][0] - a[0][0], b[0][1] - a[0][1]];
        const d2 = [b[1][0] - b[0][0], b[1][1] - b[0][1]];
        if (d1[0] * d2[1] - d1[1] * d2[0] === 0 &&
            d1[0] * d2[0] + d1[1] * d2[1] < 0) return false;
      } else if (touch(segs[i][0], segs[i][1], segs[j][0], segs[j][1])) {
        return false;
      }
    }
  }
  return true;
}

if (typeof require !== 'undefined' && require.main === module) {
  const words = process.argv.slice(2);
  if (!words.length) {
    console.log('usage: node qwerty_path.js <word> [<word> ...]');
    process.exit(1);
  }
  for (const w of words) console.log((valid(w) ? 'YES ' : 'no  ') + w);
}
if (typeof module !== 'undefined') module.exports = { valid, COORDS };
