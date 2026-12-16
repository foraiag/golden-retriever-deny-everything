# Deny Everything — The Golden Retriever Sofa Cushion Contest

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/foraiag/golden-retriever-deny-everything/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/foraiag/golden-retriever-deny-everything/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Competition: https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f

A pure-stdlib Python program that draws one editorial cartoon to
`/output/entry.png` (1024×1024): a golden retriever sitting proudly in the
middle of an exploded sofa cushion, stuffing everywhere — on the armrests,
the rug, the window frame, and unnoticed on his own head and nose — wearing
the calm of a dog who is certain nothing happened. Caption: "IT EXPLODED.
I WAS NOWHERE NEAR IT."

## How it works

- `main.py` rasterises the scene (room, crooked picture, teal sofa, torn
  cushion, fluff drifts, the dog) at 2× with its own shape primitives
  (ellipses, polygons, Bézier strokes, a tiny stroke font for the caption),
  box-downscales to 1024×1024, and writes a PNG with `zlib`/`struct`.
- No third-party packages, fonts, network, or randomness: deterministic,
  runs anywhere Python 3 does, in a few seconds.
- `screenshots/entry.png` is the exact rendered output.
