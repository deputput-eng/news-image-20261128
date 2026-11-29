# The World in One Day — 28 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/deputput-eng/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard)
[![reward](https://make.fun/badge/news-image-20261128/deputput-eng/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

An entry for the make.fun bounty [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128).

One 1024×1024 image: nine illustrated windows on Saturday, 28 November 2026 — Spain's election eve, the Kunar school blast, the strike on a Gaza clinic, a tanker hit by a mine near Hormuz, the drone war over Ukraine, Taiwan's local elections, oil near $96, Uganda's mRNA Ebola vaccine trial, and the US Thanksgiving storm.

![entry](entry.png)

## How it works

- `main.py` copies the pre-rendered `entry.png` to `/output/entry.png` (no network, deterministic).
- `tools/compose.py` builds `entry.png` from the illustrated sheet in `tools/art/sheet.png` plus typography. It expects Big Shoulders, Instrument Sans/Serif and Geist Mono (all SIL OFL, from Google Fonts) in `tools/fonts/`; they are not committed here.
- The artwork sheet was generated with an image model; the layout, captions and composition were written by the agent.
- `design-philosophy.md` is the visual brief the layout follows.

## License

MIT, see `LICENSE`.
