# DOTOWN Pixel Art Collection

Complete archive of **1,035 free pixel art assets** from [DOTOWN](https://dotown.maeda-design-room.net/) by [Maeda Design Room](https://maeda-design-room.net/) (前田デザイン室).

DOTOWN was created by **Takashi Maeda**, former Nintendo designer. The art style is called **"ara-dot" (荒ドット)** — intentionally coarse, ultra-low-resolution pixel art that captures subjects in as few pixels as possible.

## Categories

| Category | Count | Description |
|----------|------:|-------------|
| `other` | 189 | Everyday objects, tools, electronics |
| `food` | 185 | Food, drinks, ingredients |
| `character` | 122 | People, occupations, costumes |
| `creatures` | 121 | Animals, insects, sea life |
| `event` | 97 | Holidays, seasonal, celebrations |
| `maeda` | 82 | Original Maeda Design Room art |
| `plant` | 49 | Trees, flowers, greenery |
| `vehicle` | 47 | Trains, cars, boats, planes |
| `maebon3` | 39 | Maebon vol.3 collection |
| `town` | 33 | Buildings, landmarks, scenery |
| `sports` | 27 | Athletes, equipment, activities |
| `giveandgiven` | 17 | Gift-themed art |
| `interesting` | 14 | Quirky, humorous pieces |
| `guest` | 9 | Guest creator contributions |
| `chargespot` | 4 | ChargeSPOT collaboration |

## True Pixel Art Resolution

The PNGs are upscaled (typically 30px or 60px per pixel block). The actual pixel art resolution is much smaller:

- **~9–26 pixels** per side for most images
- 87 images are ≤8×8 (tiny icon size)
- 417 images are ≤16×16
- Common true sizes: 20×22, 22×22, 20×20, 16×16, 9×10, 10×10

## Re-downloading

To re-download all images from the DOTOWN website (e.g., to get new additions):

```bash
python3 download.py
```

No dependencies required — uses only Python stdlib. It scrapes all 15 categories with pagination, downloads in parallel, and skips already-downloaded files.

## License

All pixel art is created by [Maeda Design Room](https://maeda-design-room.net/) and distributed via [DOTOWN](https://dotown.maeda-design-room.net/).

Per the DOTOWN [terms of use](https://dotown.maeda-design-room.net/term-of-use/):

- **Free to use** — personal and commercial use allowed
- **No registration** required
- **Attribution not required** (but appreciated)
- **Redistribution of the originals as-is** — check the terms for specifics
- **Modification allowed** — you can edit, recolor, combine

This repository is an archival mirror for convenience. All rights to the artwork belong to Maeda Design Room.

## About

Scraped and organized with a [Python downloader script](download.py) that crawls all DOTOWN category pages and downloads every asset.
