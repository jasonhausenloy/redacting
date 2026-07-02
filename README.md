# redacting

Words whose path across a QWERTY keyboard never crosses itself.

On June 30, 2026, [Adam Aaronson](https://x.com/aaaronson) observed that
**REDACTING** is the longest English word that doesn't intersect itself on a
QWERTY keyboard. This repo is the machinery behind two blog posts:

- [jason.ml/redacting](https://jason.ml/redacting) — an essay written
  *entirely* in words that pass the rule (with a live keyboard you can test
  words on)
- [jason.ml/cutting-room](https://jason.ml/cutting-room) — notes on what
  survives and what dies, written with no rule at all

## The game

Trace the path a word makes on a QWERTY keyboard: a straight segment from
key center to key center, using the standard ANSI stagger (home row offset
+0.25 key from the top row, bottom row +0.75). A word **passes** iff that
polyline never touches itself:

- no two non-consecutive segments may cross, touch, or overlap — an endpoint
  landing on an earlier line counts as a touch
- consecutive segments share only their joint; doubling straight back along
  the same line fails
- a doubled letter (the LL in WELL) collapses to a pause, which is allowed
- revisiting any earlier key fails automatically (the path returns to a
  point it already visited)

All arithmetic is exact (integer coordinates scaled ×4), so there are no
floating-point edge cases. The Python and JavaScript implementations agree
on all 234,454 words in web2.

## Results

Against `/usr/share/dict/words` (web2, 234,454 letters-only words):
**9,126 words survive — 3.89%.**

| length | valid | total | rate |
|-------:|------:|------:|-----:|
| 2 | 139 | 139 | 100.0% |
| 3 | 1,143 | 1,300 | 87.9% |
| 4 | 2,744 | 5,006 | 54.8% |
| 5 | 2,563 | 9,981 | 25.7% |
| 6 | 1,637 | 17,469 | 9.4% |
| 7 | 664 | 23,723 | 2.8% |
| 8 | 180 | 29,853 | 0.6% |
| 9 | 30 | 32,295 | 0.1% |
| 10+ | 0 | 102,000+ | 0.0% |

Nothing survives past nine letters. The nine-letter survivors include
REDACTION, OBFUSCATE, SUFFOCATE, POLLINATE, ASSERTION, TREADMILL and
TOOLMAKER (REDACTING itself is not a web2 headword, but passes).

30 of the 100 most common English words fail, including: that, this, with,
you, your, have, they, what, which, their, there, when, here, also, first,
would, were.

Words containing J, K, or W survive at 2–4× the base rate (they live at the
edges); Q is the deadliest letter to contain.

## Files

- `qwerty_path.py` — checker + CLI (`check`, `dict`, `file`, `filter` modes)
- `qwerty_path.js` — same logic for node or the browser
- `words/valid-web2.txt` — all 9,126 survivors, longest first
- `words/valid-common.txt` — the 2,293 survivors among the 10,000 most
  common English words, in frequency order (useful if you want to *write*
  under the rule)

## Usage

```bash
# check words
python3 qwerty_path.py check redacting keyboard claude qwerty
node qwerty_path.js redacting keyboard claude qwerty

# check every word of an essay (exits 1 and lists offenders)
python3 qwerty_path.py file essay.txt

# regenerate the survivor list from any word list
python3 qwerty_path.py dict /usr/share/dict/words > survivors.txt
```

## License

MIT
