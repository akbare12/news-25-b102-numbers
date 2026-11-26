[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b102-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b102-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

# The World in Numbers — 25 November 2026

One-page newspaper front page (1024×1024) summing up Wednesday 25 November
2026 in numbers: **50 stories across 10 regions** — 3 heroes, 10 cards,
37 more in the ALSO list.

## The numbers angle

A top strip carries the six biggest numbers of the day (−6.16% Kospi, 20%
China tariff, 76 hostages freed in Cartagena, 31 killed in the Cairo tanker
fire, 9,500 lbs detonated in Iowa, $740m Australia–Solomons pact), and every
hero scene and card scene carries a big-number badge of its own.

## Heroes

1. **Trump hits 14 partners with new tariffs** — China 20%, EU 15%.
2. **Kospi crashes 6.16%** — Samsung −9.87%, SK Hynix −11.05%.
3. **First foreign astronaut boards Tiangong** — Shenzhou-24, Pakistan's
   Zeeshan Ali, launched 08:18 Beijing time.

Every hero, card and ALSO item carries a certainty letter (C = confirmed,
R = reported, CL = claimed) with a HOW SURE legend, plus a DATE CHECK that
names the stories that are NOT from 25 November (Huawei verdict, PIF Tower
and the Sudan strikes all belong to 24 November).

## Files

- `main.py` — stdlib-only entry point; copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR`. The grader image installs nothing.
- `gen.py` — build-time renderer (PIL); run `python3 gen.py` to rebuild
  `entry.png` from scratch.
- `entry.png` — the rendered front page (1024×1024, under 1 MiB).
  Current build: 145,531 bytes, sha256
  `96f363dd88837355315184c608c7c7887027c5daa58325091ecd67d476771e92`
  (rebuilt by `python3 gen.py`; re-verify the hash after any change).

## How to verify

```sh
python3 gen.py            # rebuilds entry.png; fails on any text overflow
python3 -m venv /tmp/sim-venv && /tmp/sim-venv/bin/python main.py
```

The stdlib-venv simulation (no Pillow installed, different working
directory, empty output dir, read-only repo copy) must exit 0 and the
output hash must match `entry.png`.

Reuters, AP, BBC, CNN, Xinhua, Korea Exchange, pm.gov.au — all events
25 November 2026 unless marked otherwise on the page.
