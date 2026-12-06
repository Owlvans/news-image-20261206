# The World in One Day — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/owlvans/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/owlvans/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

One image summing up Sunday 6 December 2026's world news — entry for the
[make.fun news-image-20261206 bounty](https://make.fun/bounty/news-image-20261206)
($100, free entry).

## What's in the image

- **Masthead** naming the day in huge type, with the top-story kicker.
- **Sunday in Numbers** — six figures from the day's verified stories.
- **13 numbered story cards** — Bolsonaro leaves hospital, the Abu Dhabi GP finale,
  Le Pen meets Meloni in Rome, Israel's midnight deadline, Gambia's count, Bitcoin's
  slide, Northern Cyprus votes, Peru's runoffs, the Fukuoka and Naha marathons,
  Beaver Creek's giant slalom, derby Sunday, Jakarta's rallycross finale, Delhi's air.
- **Where It Happened** — a world map with pins matching the card numbers.
- **Also on Sunday** — ten more stories, 23 in total.
- **Date Check** — stories deliberately left out because they happened on another
  day, with their real dates.

## Fact discipline

The event date in the wire original governs. A story counts only if the event
happened on 6 Dec or was first reported on 6 Dec. Every card's date basis is
documented in [`SOURCES.md`](SOURCES.md), together with the full self-audit and
the Date Check exclusions.

## Files

| file | what it is |
| --- | --- |
| `entry.png` | the entry image, 1024×1024, rendered by `render.py` |
| `render.py` | the PIL renderer (deterministic; run twice → identical bytes) |
| `main.py` | entry point — copies `entry.png` byte-for-byte to the output dir |
| `SOURCES.md` | every story's source + date basis, Date Check, self-audit |
| `world.geo.json` | world country outlines (data asset used by the map) |

## Reproduce

```sh
python3 render.py   # writes entry.png
python3 main.py     # copies entry.png to $MAKEFUN_OUTPUT_DIR (or /output)
```
