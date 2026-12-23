# The Cat Clearly Did Not Knock Over That Mug

[![make.fun](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d.svg)](https://make.fun/c/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d) [![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/chuen4802-rgb/cat-mug-innocent-446/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d) [![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d/chuen4802-rgb/cat-mug-innocent-446/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d)

A procedurally illustrated 1024×1024 PNG, rendered with nothing but the
Python standard library (`zlib` / `struct` / `math`).

## The scene

An orange tabby sits bolt upright on a kitchen table in the morning light —
front paws pressed together and perfectly aligned, tail wrapped neatly around
them, pupils blown wide, staring straight at the viewer with total innocence.
Beside it, the evidence: a teal mug lying on its side, coffee still dripping
from the lip into a glossy puddle with splash droplets, and two incriminating
coffee paw-prints trailing from the spill toward the cat. It clearly did not
knock over that mug.

## How it was chosen

Ten compositions were scored on joke speed, expression, composition and
craft feasibility (see `CANDIDATES.md`). The upright-denial staging won
because the humour is the contrast: a cat performing innocence at maximum
effort next to a crime scene that accuses it by itself.

## How it renders

`main.py` paints the frame shape by shape — scanline ellipse/polygon fills,
capsule and Bézier strokes for the tail, whiskers and mug handle, rotated
ellipses for the mug mouth and coffee surface, alpha-blended light wash,
shadows — then writes a true-colour PNG by hand.

## Run

```sh
python3 -P -s main.py   # writes /output/entry.png (1024×1024)
```
