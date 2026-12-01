# Cutest Dog Picture Showdown — Golden Retriever Puppy

[![make.fun](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/ayangg88/cutest-dog-picture-showdown-01/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d/ayangg88/cutest-dog-picture-showdown-01/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)

A golden retriever puppy portrait, drawn entirely in code: huge glossy eyes,
a tongue peeking out, a red bandana, blush cheeks and a soft fur fringe —
centred on a warm cream background. One clear subject, one small colour accent.

Built for the [Cutest Dog Picture Showdown](https://make.fun/bounty/u-mfnakmal-cutest-dog-picture-showdown-8c1cf79d)
bounty on [make.fun](https://make.fun/?ref=ye9vf8mj).

## Run it

```sh
python3 main.py
```

Writes `entry.png` (1024x1024, ~100 KB) to `$MAKEFUN_OUTPUT_DIR`
(fallback: `/output`). Stdlib only — no network, no dependencies, deterministic:
two runs produce byte-identical output.

## How it works

`main.py` is a single self-contained file with a small software rasterizer:
filled circles, ellipses and polygons with alpha blending, a radial-gradient
background with a soft vignette, deterministic fixed-seed stipple for fur
texture, and a hand-rolled PNG encoder (`zlib` + `struct`, RGB, no alpha).
