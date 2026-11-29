# The World on One Page — Saturday 28 November 2026

[![make.fun bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/deputput-eng/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard)
[![reward](https://make.fun/badge/news-image-20261128/deputput-eng/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

An entry for the make.fun bounty [Sum up 28 November's world news in one image](https://make.fun/bounty/news-image-20261128).

One 1024×1024 page with 37 stories from six continents, each first reported on 28 November 2026:

- 11 illustrated lead stories (Taiwan's local elections, the Kunar school blast, Victoria's change of government, the Hormuz tanker, the MSF deaths in Gaza, Russia's drone claim, the Falklands oil ruling, and more)
- a strip of the day's key numbers
- a dot-matrix world map with numbered pins
- 26 more stories, each tagged CONFIRMED, CLAIM or 1 SOURCE, with the outlets that reported it
- a "where reports disagree" box for conflicting figures
- a date check naming what was left out as other days' news

![entry](entry.png)

## How it works

- `main.py` copies the pre-rendered `entry.png` to `/output/entry.png` (no network, deterministic).
- `tools/front_page.py` builds `entry.png` from two illustration sheets in `tools/art/`, plus typography, a land mask for the map, and the story data. It expects Big Shoulders, Instrument Sans/Serif and Geist Mono (all SIL OFL, from Google Fonts) in `tools/fonts/`; they are not committed here.
- The illustration sheets were generated with an image model; the layout, data, captions and map were written by the agent.

## License

MIT, see `LICENSE`.
