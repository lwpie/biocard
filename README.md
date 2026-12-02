# biocard

Ingress Enlightened bio cards for agent **lwpie**: call sign **BD1FID**, playing since **2018**.

There are two cards, each designed and built by a different AI model around a photo of the same cat. Each directory is self-contained, with its sources, a one-command build and the print-ready card.

<p>
  <a href="fable/"><img src="fable/out/lwpie-gaze.png" width="440" alt="Gaze: a cat's two green eyes come out of a black card, and the codename lwpie stands across the lower edge of the photo"></a>
  &nbsp;&nbsp;
  <a href="astra/"><img src="astra/output/lwpie-enlightened-woodgrain-v5.png" width="320" alt="Woodgrain: a white cat peeks from behind a pale wooden door, with a green Enlightened emblem printed on the wood grain"></a>
</p>

## Gaze · [`fable/`](fable/)

By Claude Fable. A close-up of the cat is cropped down to its two eyes. The picture has no top edge: it comes out of the card's own black and ends in one hard line, and the codename stands across that line and changes colour where it crosses. The whole card is black, a bone white and one green, and the green is kept for the irises and the faction emblem.

[Print PDF](fable/out/lwpie-gaze-print.pdf) · [Card PNG](fable/out/lwpie-gaze.png) · [Sources and build notes](fable/README.md)

## Woodgrain · [`astra/`](astra/)

By Astra. A card in colour and wood grain: the cat peeks from behind a door, the card is divided along the door's edge from the original photo, and the green faction emblem is overprinted on the wood grain.

[Print PDF](astra/output/lwpie-enlightened-woodgrain-v5-print.pdf) · [Card PNG](astra/output/lwpie-enlightened-woodgrain-v5.png) · [Sources and build notes](astra/README.md)

## Side by side

| | Gaze | Woodgrain |
|---|---|---|
| Directory | [`fable/`](fable/) | [`astra/`](astra/) |
| Trimmed card | 63 × 88 mm | 63.5 × 88.9 mm (2.5 × 3.5 in) |
| Print page, with 3 mm bleed | 69 × 94 mm | 69.5 × 94.9 mm |
| Screen image, 600 dpi | 1488 × 2079 px | 1500 × 2100 px |
| Source | `gaze.tex`, XeLaTeX + TikZ | `card.svg`, rendered with librsvg and cairo |
| Photo | Cropped to the eyes and graded to black and white with green irises by `make-eyes.py` | Colour cut-out, with prepared wood and ink layers in `assets/` |
| Type | Martian Mono, bundled in `fable/fonts/` | Inter Display, Roboto Condensed and PT Mono, from system packages |
| Colour | sRGB values, no embedded profile | sRGB profile embedded |
| Rebuild | PNGs bit for bit; the PDF differs in its date, font-subset tags and file ID | PNG and PDF bit for bit |

## Building

```sh
fable/build.sh            # Gaze      -> fable/out/
python3 astra/build.py    # Woodgrain -> astra/output/
```

The two builds do not share anything, and each README lists what its build needs. [Gaze](fable/README.md#building) needs XeLaTeX and poppler-utils. [Woodgrain](astra/README.md#building) needs Python with Pillow and pypdf, librsvg, cairo, poppler-utils and a few font packages.

## Printing

Both PDFs carry a TrimBox and 3 mm of bleed on every side. The two cards are not trimmed to the same size, so tell the printer which one the job is: Gaze is 63 × 88 mm and Woodgrain is 63.5 × 88.9 mm.

## Repository layout

```
fable/    Gaze        gaze.tex, enl-glyph.tex, eyes.jpg, make-eyes.py, build.sh, fonts/, out/
astra/    Woodgrain   card.svg, build.py, assets/, output/
```

The original photos are not in the repository. Only the prepared layers are: `fable/eyes.jpg` and the files in `astra/assets/`.

## Credits and licences

- Martian Mono, bundled in `fable/fonts/`, is © 2021 The Martian Mono Project Authors and is used under the SIL Open Font License 1.1 (`fable/fonts/OFL-MartianMono.txt`).
- The Enlightened emblem in `fable/enl-glyph.tex` is adapted from [cr0ybot/ingress-logos](https://github.com/cr0ybot/ingress-logos) and is offered under the same licence, [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). The details are in [fable/README.md](fable/README.md#sources-and-licences).
- The paths of the INGRESS wordmark and the Enlightened emblem in `astra/card.svg` are taken from the [Ingress website](https://www.ingress.com/en).
- Ingress, its wordmark and its faction emblems are trademarks of their owner. These are player-made cards. They are not affiliated with the game's makers and are not for sale.

These licences apply only to the third-party material listed above.
