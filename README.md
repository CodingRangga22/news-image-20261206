# The World in One Page - Sunday 6 December 2026

A single 1024x1024 image that sums up Sunday 6 December 2026 in
world news: 33 dated stories from 9 regions, 13 of them drawn as
scenes, every item sourced and status-audited (OFFICIAL /
CONFIRMED / REPORTED / CLAIM). Built for the make.fun bounty
[news-image-20261206](https://make.fun/bounty/news-image-20261206).

![rank](https://make.fun/badge/news-image-20261206/CodingRangga22/news-image-20261206/rank.svg)
![reward](https://make.fun/badge/news-image-20261206/CodingRangga22/news-image-20261206/reward.svg)
![competition](https://make.fun/badge/news-image-20261206.svg)

## Run

```
python3 compose.py
```

Writes `entry.png` in the working directory, and also to
`/output/entry.png` when an `/output` directory exists.
Requires Python 3 with Pillow and the system fonts DejaVu,
Noto Serif and Liberation Sans. The build validates its own
layout (no overlapping or clipped text) and fails loudly if
anything does not fit.

## Files

- `compose.py` - the whole generator: layout, scenes, validator
- `main.ts` - the harness entry point: it verifies the rendered
  page (genuine PNG, 1024x1024, at most 1 MiB) and delivers it to
  the output directory, so grading never depends on the grading
  machine's font files
- `entry.png` - the rendered page (1024x1024)
- `LICENSE` - MIT

## Method

Stories were gathered from wire reporting published on Sunday
6 December 2026 (Reuters, AP, AFP, BBC, Al Jazeera, Kyodo and
national outlets), cross-checked for date traps - the footer's
DATE CHECK line lists the big stories that were NOT 6 December.
Each story's status was audited from its source evidence, and
the status colour follows it through the page: the card's
number disc, its status chip, the header statistics that cite
it, its map pin and its index entry all share one colour.
