[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Huntter12/news-image-20261205-entry/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Huntter12/news-image-20261205-entry/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# news-image-20261205 — "THE WORLD TODAY"

Sum up Saturday 5 December 2026's world news in one image.

## The image

A broadsheet front page for 5 December 2026:

- **Masthead** — "THE WORLD TODAY", Saturday 5 December 2026.
- **Stats strip** — Bitcoin below $50,000 · 5 killed at Sarov · RBI rate
  6.00% (+50bp) · 23 dead off Tunisia · Fear Index 4/100.
- **Three pictured leads** — Bitcoin's crash below $50,000; hostages seized
  at Barrick's Reko Diq mine in Pakistan; the Fort Hood firing-squad
  execution set for 1 p.m. CT.
- **Three pictured mediums** — the Sarov blast (5 killed); India's jumbo
  rate hike to 6%; Google and Mozilla ditching P-256 encryption.
- **Pin map** — 12 numbered pins from Fort Hood to Beijing, with a key.
- **In brief** — 16 more stories: US jobs, Nvidia, Ukraine, migrants, UN
  aid, Syria, Madagascar, Bolton, Hasina, Kim's China visit, Indian
  politics, chess, Kuno cheetahs, Kashmir weather, Lebanon.
- **Day timeline** — six beats from dawn to night.
- **DATE CHECK footer** — every story happened, or was first reported,
  on 5 December 2026; sources Reuters, WSJ, BBC, CNN, AP, The Hindu.

All stories were verified against named news sources before drawing;
see `stories.md` for the source list and the notes on disputed figures
(Reko Diq hostage count) and scheduled events (Fort Hood execution).

## How to run

```sh
python3 build.py        # renders entry.png (1024x1024, deterministic)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/
```

`main.py` is stdlib-only: it copies the bundled `entry.png` to
`$MAKEFUN_OUTPUT_DIR` (mode 0644) after verifying the PNG magic bytes.
`build.py` uses Pillow locally to render the page; it is not needed by
the entrypoint.

## Files

- `main.py` — entrypoint (copier)
- `build.py` — Pillow renderer
- `entry.png` — the finished front page (1024x1024)
- `stories.md` — verified stories + sources
- `judge-notes.md` — picture-editor review of the render
