# makefun-news-image-20261203 — slot 3 (front page)

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/adeqaila/makefun-news-image-20261203-slot3/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/adeqaila/makefun-news-image-20261203-slot3/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Slot 3 entry for make.fun `news-image-20261203`: "Sum up 3 December's world
news in one image" ($100, 50 paid places, deadline 5 Dec 2026 07:00 WIB).
Slot 3 REPLACES slot 2 (ATLAS, map-led) on the board — it is built to beat it.

## The page — front page, top-1 visual system in full

One broadsheet page — "The World in One Day" — drawn programmatically with
PIL + Liberation fonts from **29 stories** (13 drawn scenes + 16 briefs),
all verified against reporting of Thursday 3 December 2026. The composition
follows the visual system of the day's leading entry in full: a navy
masthead with the date as the giant title, a black ticker, a six-number
strip with superscript story refs, a THURSDAY IN UTC timeline strip, three
lead cards (Kyiv widest), a 5×2 grid of numbered scene cards, a bottom
tier split between a pinned dot-matrix map and a two-column ALSO block,
and TWO verification strips — an orange DATE CHECK band (every item dated)
plus a separate EXCLUDED strip — and a footer with the status legend.
Every source line carries the "3 Dec ·" prefix, and the counts agree
everywhere: 29 stories, 13 scenes, 16 briefs, 13 regions.

- **3 leads**: Kyiv mall drone strike, killing 5 city-wide (4 at the Oasis
  mall, 1 elsewhere in Kyiv; 31 hurt, 19 in hospital — KMVA/Klitschko
  12:14–12:29), November averages +2.05°C (Copernicus — first month past
  2°C), India's 850-seat plan advances; states to ratify — each with WHY IT
  MATTERS, two named sources, a status chip.
- **10 more scenes**: US jobless claims fall to 181,000 (lowest since
  1969), EU curbs Russian visas in 8 steps, Huang grilled 12 hours in the
  Senate chip hearing, Gaza winter storm / 4,902 families, Nepal declares
  3,915 flood missing dead, Kim wraps a 3-day Beijing visit, ±6,000 cross
  into Burundi by 2 Dec (AP via local officials), Congress enacts security Amendment
  142/2026, M5.3 quake off Mackay felt along 1,100 km, Europa Clipper
  20:14 UTC.
- **16 briefs** in ALSO, numbered 14–29, following the leading entry's set:
  El Niño strongest since 1950, Houthi debris injures 4 in Riyadh, EU
  blames Meta (6% fine risk), Denmark joins the France nuclear pact, Haiti
  retakes the Carrefour plant, Trump signs the bipartisan bill 249–176,
  BHP/Lundin $8.7B Vicuña copper project, Brent $92.94, Nasdaq/Dow, yen 161,
  six MPs back Eisenkot, Hezbollah fans clash in Beirut, Guards claim 1
  tanker mined (US doubts), Muhyiddin freed of 1 sedition charge,
  Ethiopia presidency overhaul, Sindarov leads 5–3. Every one with a named
  source.
- **DATE CHECK** records what is NOT 3 December (29 Nov Spain vote, 30
  Nov Duterte trial, 1 Dec Estonia crossings shut, 2 Dec Kyiv blast, MLB
  lockout) so nothing stale is counted as the day's news.
- **EXCLUDED** lists look-alikes that are not 3 December at all (Ituri
  ~50,000 since 19 Nov; Sri Lanka 355 flood dead, Dec 2025; the IRGC
  5-tanker claim of 1 Dec) — none of them appears as a story on the page.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` copies the committed `entry.png` into the output directory and
verifies the copy is the same size, then checks the gate (whole PNG,
at most 1 MiB, at most 1024×1024). The program runs twice and writes the
same bytes both times (the image is a fixed file).

## Files

- `entry.png` — the entry image (1024×1024).
- `main.ts` — the entry program (copies `entry.png` to the output dir).
- `draw_slot3.py` — the renderer (PIL; all scenes, layout and wording
  written here from scratch).

## Numbers

- 29 stories, 13 drawn scenes, 16 briefs, 13 regions.
- Render deterministic (two renders byte-identical); `main.ts` run twice
  byte-identical.
