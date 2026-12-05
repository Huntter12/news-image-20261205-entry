# Judge notes — entry.png (v1, rendered 5 Dec 2026 ~00:35 UTC)

Viewed the full 1024x1024 render as a picture editor.

## What reads well
- Masthead + date unmistakable: "THE WORLD TODAY / SATURDAY 5 DECEMBER 2026".
- Stats strip: all 5 labels fully inside, last one ("FEAR INDEX 4/100") clear.
- Leads: Bitcoin candlestick chart with $50,000 line and red arrow is the
  strongest scene; Reko Diq desert/mine/truck reads; Fort Hood flag + gate
  + clock reads.
- Map: continents recognisable, 12 numbered pins + matching key list.
- Brief grid: 16 one-line briefs, no overflow; timeline 6 beats legible;
  DATE CHECK footer states the date and sourcing rule.

## Flaws found and fixed
1. Fort Hood caption "SET FOR 1 P.M. CT TODAY" overlapped the gate box →
   gate moved right, caption shortened to "1 P.M. CT".
2. Sarov caption sat on the yellow window row (white on yellow, unreadable)
   → moved to top-left on dark sky.
3. RBI "6%" collided with the pediment roof → building compressed to top
   half, "6%" drawn clean below it.
4. Crypto padlock overflowed the 96px scene into the headline → padlock
   shrunk to fit inside the scene.
5. 11 briefs + all 6 timeline labels overflowed their columns on first
   render (measured with PIL) → all shortened before the first view.

## Remaining nits (accepted)
- Reko Diq haul truck is half-hidden behind the mountain slope; still
  readable as a truck. Headframe reads as a simple tripod.
- Timeline beats are a day-arc (DAWN…NIGHT), not clock times; events are
  real but some were reported on 4 Dec and are presented as the day's news
  cycle — footer states the "happened or first reported" rule honestly.
- Fort Hood execution is scheduled for 1 p.m. CT on 5 Dec (after build
  time); the image says "set for today", never that it has happened.
