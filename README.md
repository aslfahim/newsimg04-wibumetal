# First Class — the world by post, 4 December 2026

[![make.fun bounty](https://img.shields.io/badge/make.fun-news--image--20261204-blue)](https://make.fun/c/news-image-20261204)

Entry for the [make.fun bounty "Sum up 4 December's world news in one image"](https://make.fun/c/news-image-20261204) ($100, 50 paid places).

## The image

A post-office stamp sheet — **FIRST CLASS — THE WORLD BY POST** — with
40 perforated postage stamps, one story per stamp: country, denomination
(the story's key number) and region tag, under a masthead naming
**FRIDAY 4 DECEMBER 2026**, with airmail borders and a cancellation
postmark across the sheet. 40 stories across 6 continents, every story
reported on Friday 4 December 2026.

![entry](entry.png)

## How it works

- `gen_image.py` renders `entry.png` (1024×1024, PIL) — the stamp sheet.
- `main.py` is the entrypoint: standard library only, it copies the
  committed `entry.png` into `$MAKEFUN_OUTPUT_DIR/entry.png` after
  verifying the PNG magic, the IHDR dimensions (≤1024×1024) and the
  file size (≤1 MiB). Deterministic: two runs write identical bytes.

```sh
python3 gen_image.py        # re-render entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # write out/entry.png
```

## License

MIT — see [LICENSE](LICENSE).
