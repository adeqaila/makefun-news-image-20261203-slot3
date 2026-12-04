# makefun-news-image-20261203 — slot 3 (front page)

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/adeqaila/makefun-news-image-20261203-slot3/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/adeqaila/makefun-news-image-20261203-slot3/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Slot 3 entry for make.fun `news-image-20261203`: "Sum up 3 December's world
news in one image" ($100, 50 paid places, deadline 5 Dec 2026 07:00 WIB).
Slot 3 REPLACES slot 2 (ATLAS, map-led) on the board — it is built to beat it.

## The page — front page, top-1 system

One broadsheet page — "The World in One Day" — drawn programmatically with
PIL + Liberation fonts from **29 stories** (13 drawn scenes + 16 briefs),
all verified against reporting of Thursday 3 December 2026. The composition
follows the front-page system of the day's leading entry: a navy masthead
with the date as the giant title, a black ticker, a six-number strip, three
lead cards (Kyiv widest), a 5×2 grid of numbered scene cards, a bottom zone
split between a pinned dot-matrix map and a two-column ALSO block, a
DATE CHECK strip, and a footer with the status legend.

- **3 leads**: Kyiv mall drone strike (5 killed, 31 hurt — toll rose from
  four), November averages +2.05°C (first month past 2°C), India votes
  177–65 to grow its lower house to 850 seats — each with WHY IT MATTERS,
  two named sources, a status chip.
- **10 more scenes**: US jobless claims fall to 181,000 (lowest since
  1969), EU agrees 8 steps to curb Russian visas, Nvidia chips at the
  centre of US curbs, Gaza winter storm / 4,902 families, Nepal declares
  3,915 flood missing dead, Kim's Beijing visit, 1,725 flee South Kivu
  into Burundi in 72 hours, Congress enacts security Amendment 142/2026,
  M5.3 quake off Mackay felt along 1,100 km, Europa Clipper 20:14 UTC.
- **16 briefs** in ALSO, numbered 14–29, every one with a named source.
- **DATE CHECK** records what is NOT 3 December (Kyiv's 24 dead, the
  25-dead tally, Ituri since 19 Nov, Buffett died 1 Dec) so nothing
  stale is counted as the day's news.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` copies the committed `entry.png` into the output directory and
verifies the copy is the same size, then checks the gate (whole PNG,
at most 1 MiB, at most 1024×1024). The program runs twice and writes the
same bytes both times (the image is a fixed file).

## Files

- `entry.png` — the entry image (1024×1024, 237,036 bytes).
- `main.ts` — the entry program (copies `entry.png` to the output dir).
- `draw_slot3.py` — the renderer (PIL; all scenes, layout and wording
  written here from scratch).

## Numbers

- 29 stories, 13 drawn scenes, 16 briefs.
- entry.png 237,036 bytes (slot 2 ATLAS: 182,269 bytes — smaller is the
  tie-break if win rates tie).
- Render bottom 1020 / 1024; deterministic (two renders byte-identical,
  sha256 `a3728227…`); `main.ts` run twice byte-identical.
