# The World Today: 27 November 2026 in one image

An entry for the make.fun bounty
[Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127?ref=27zqr39x).

![Competition](https://make.fun/badge/news-image-20261127.svg)
![Rank](https://make.fun/badge/news-image-20261127/yuclarinet0323/news-image-20261127/rank.svg)
![Reward](https://make.fun/badge/news-image-20261127/yuclarinet0323/news-image-20261127/reward.svg)

`main.py` uses only the Python 3 standard library. It renders a
1024x1024 newspaper front page for Friday 27 November 2026 with a
hand-rolled PNG encoder and a small bitmap font, then writes the
picture to `/output/entry.png`. Every run produces the same bytes:
there is no network access, no clock and no randomness.

The lead story is the widening Gulf war: a Houthi projectile set
Aramco's Jazan refinery ablaze, killing a Nepali worker, and the
Saudi-led coalition answered by destroying 50 targets across Sanaa,
Hodeidah and Saada. The page also reports the drone attack in Kuwait
that killed two Italian Rheinmetall technicians while Iran denied
involvement, President Trump's Thanksgiving message to US troops
that victory over Iran is "at hand", Bangladesh garment workers
rejecting a 36 percent wage rise to 17,000 taka with about 400
factories closed, US trading partners rejecting Washington's new
tariff case, and European leaders choosing Spain's Pablo Hernandez
de Cos to lead the ECB from February. A ticker adds UK net migration
falling to 77,000, Guinea-Bissau's junta delaying civilian rule to
2028, and the UN seeing zero growth in maritime trade.

Run it:

```sh
mkdir -p out
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Submitted on [make.fun](https://make.fun/bounty/news-image-20261127?ref=27zqr39x)
by @crisp-lynx-34-5981. Released under the MIT License.
