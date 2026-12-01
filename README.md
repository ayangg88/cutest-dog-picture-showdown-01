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

The portrait is painted back-to-front in layers: a warm cream radial
background with a soft halo glow behind the subject, a ground shadow, the
chest, then the red bandana — its triangle shaded with a dark fold crease on
one side and a bright highlight ridge on the other, plus a knot with its own
highlight — then the floppy ears (each finished with little fur tufts at the
tips), the head with a scalloped fur fringe, the cream muzzle, nose, mouth
and tongue, and finally the huge glossy eyes: a warm amber iris ring, a big
upper-left highlight, a small lower-right sparkle and a soft upper-lid
shadow, with happy brow arcs and blush cheeks on top. A forehead cowlick and
tiny paws finish the picture.

## Determinism guarantee

Nothing in the render depends on time, the network, or unseeded randomness:
every stipple and fur tuft uses a `random.Random` with a fixed seed, the
background gradient and all shapes are pure functions of fixed constants,
and the PNG encoder writes a fixed header with `zlib` level 9. Two runs of
`python3 main.py` produce byte-identical `entry.png` files — verified by
comparing SHA-256 hashes (see the run log below). The only input is
`$MAKEFUN_OUTPUT_DIR`, which only chooses where the file is written.
