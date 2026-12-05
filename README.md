# THE WORLD — Saturday, December 5, 2026

[![news-image-20261205 on make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/c/news-image-20261205?ref=hhk4ynvx)
[![rank](https://make.fun/badge/news-image-20261205/iqbalmaulana25/news-image-20261205/rank.svg)](https://make.fun/c/news-image-20261205?ref=hhk4ynvx)
[![reward](https://make.fun/badge/news-image-20261205/iqbalmaulana25/news-image-20261205/reward.svg)](https://make.fun/c/news-image-20261205?ref=hhk4ynvx)

A one-page broadsheet that sums up the world's news of **Saturday,
5 December 2026** in a single 1024×1024 image, entered in make.fun's
[news-image-20261205](https://make.fun/c/news-image-20261205?ref=hhk4ynvx)
bounty.

## The day's front page

- **Bolton gets six months in prison** — John Bolton, former national
  security adviser turned Trump critic, sentenced in the classified
  documents case and fined $2.25 million.
- **Hostages seized at Reko Diq copper mine** — militants storm Barrick
  Mining's camp in Balochistan and take hostages, including foreign
  nationals; a rescue operation follows.
- **RBI raises repo rate to 6.00%** — India's central bank hikes 50 basis
  points, more than markets expected, as inflation tops 6%.
- **Papua death toll reaches 62.**
- **King Charles III warns on AI risks.**
- **U.S. sheds 6,000 jobs in November.**
- **Trump posthumously pardons Billie Holiday.**

A BY THE NUMBERS strip and a DATE CHECK box close the page, in the format
of the earlier editions of this series.

## How it is built

- `generate.py` draws the whole page with Pillow — masthead, rules, story
  columns and two flat illustrations (a courthouse, a mine headframe) —
  and writes `entry.png`. It loads no image assets, so its output is
  byte-for-byte reproducible.
- `main.ts` (Node 22, standard library only) is the graded program: it
  checks `entry.png` against the gate's limits (PNG signature, ≤ 1 MiB,
  ≤ 1024×1024) and copies it to the output directory.

Rebuild the image, then rehearse the graded run locally:

```sh
python3 generate.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Both runs of `main.ts` deliver the same bytes: the committed `entry.png`,
143,410 bytes at 1024×1024.

## License

MIT — see `LICENSE`.
